#include <algorithm>
#include <cmath>
#include <cstdio>
#include <embree4/rtcore.h>
struct V {
  float x, y, z;
  V operator+(V b) const { return {x + b.x, y + b.y, z + b.z}; }
  V operator-(V b) const { return {x - b.x, y - b.y, z - b.z}; }
  V operator*(float s) const { return {x * s, y * s, z * s}; }
  V operator*(V b) const { return {x * b.x, y * b.y, z * b.z}; }
  float dot(V b) const { return x * b.x + y * b.y + z * b.z; }
  float len() const { return sqrtf(dot(*this)); }
  V unit() const { return *this * (1.f / std::max(len(), 1e-10f)); }
};
static RTCDevice dev = rtcNewDevice("");
static RTCScene scene = nullptr;
extern "C" void load(int count, V *points) {
  if (scene)
    rtcReleaseScene(scene);
  scene = rtcNewScene(dev);
  auto geo = rtcNewGeometry(dev, RTC_GEOMETRY_TYPE_TRIANGLE);
  auto v = (V *)rtcSetNewGeometryBuffer(
      geo, RTC_BUFFER_TYPE_VERTEX, 0, RTC_FORMAT_FLOAT3, sizeof(V), count * 3);
  auto f = (unsigned *)rtcSetNewGeometryBuffer(geo, RTC_BUFFER_TYPE_INDEX, 0,
                                               RTC_FORMAT_UINT3, 12, count);
  for (int i = 0; i < 3 * count; i++) {
    v[i] = points[i];
    f[i] = i;
  }
  rtcCommitGeometry(geo);
  rtcAttachGeometry(scene, geo);
  rtcReleaseGeometry(geo);
  rtcCommitScene(scene);
}
RTCRay ray(V p, V d, float far) {
  return {p.x, p.y, p.z, .001f, d.x, d.y, d.z, 0, far, ~0u, 0u, 0u};
}
extern "C" void cast(int count, V *from, V *dir, int *index, V *uv) {
#pragma omp parallel for
  for (int i = 0; i < count; i++) {
    RTCRayHit h{};
    h.ray = ray(from[i], dir[i], 1e5);
    h.hit.geomID = RTC_INVALID_GEOMETRY_ID;
    rtcIntersect1(scene, &h);
    index[i] = h.hit.geomID == RTC_INVALID_GEOMETRY_ID ? -1 : h.hit.primID;
    uv[i] = {h.hit.u, h.hit.v, h.ray.tfar};
  }
}
#include <vector>
// Conservative coverage. Closest edge supplies the texels just outside a chart.
extern "C" void raster(int count, float *uv, int *rect, int width, int *id,
                       V *bary) {
  std::vector<float> score(width * width, -1e8);
  for (int i = 0; i < count; i++, uv += 6, rect += 4) {
    float x = uv[0], y = uv[1], a = uv[2] - x, b = uv[3] - y, c = uv[4] - x,
          d = uv[5] - y, D = a * d - c * b;
    int xl = floorf(x + std::min({a, c, 0.f}) - 1),
        xr = ceilf(x + std::max({a, c, 0.f}) + 1);
    int yl = floorf(y + std::min({b, d, 0.f}) - 1),
        yr = ceilf(y + std::max({b, d, 0.f}) + 1);
    for (int j = std::max(rect[1], yl); j <= std::min(yr, rect[3]); j++)
      for (int k = std::max(rect[0], xl); k <= std::min(xr, rect[2]); k++) {
        float dx = k - x, dy = j - y, s = 0, t = 0;
        if (fabsf(D) > 1e-6) {
          s = (dx * d - dy * c) / D;
          t = (dy * a - dx * b) / D;
        } else
          s = t = 1.f / 3;
        float weight = std::min({s, t, 1 - s - t});
        V h = {1 - s - t, s, t};
        if (weight < 0) {
          float best = 1e8f;
          for (int m = 0; m < 3; m++) {
            int l = (m + 1) % 3;
            float u = uv[2 * m], v = uv[2 * m + 1], e = uv[2 * l] - u,
                  f = uv[2 * l + 1] - v;
            float r = std::clamp(((k - u) * e + (j - v) * f) /
                                     (e * e + f * f + 1e-12f),
                                 0.f, 1.f);
            float X = k - u - r * e, Y = j - v - r * f, dist = X * X + Y * Y;
            if (dist < best) {
              best = dist;
              float w[3] = {};
              w[m] = 1 - r;
              w[l] = r;
              h = {w[0], w[1], w[2]};
            }
          }
          weight = -best;
        }
        int z = j * width + k;
        if (weight > score[z]) {
          score[z] = weight;
          id[z] = i;
          bary[z] = h;
        }
      }
  }
}
bool freeRay(V x, V d, float r) {
  auto v = ray(x, d, r);
  rtcOccluded1(scene, &v);
  return v.tfar > 0;
}
struct Light {
  V p, rgb;
  float watts;
};
struct Panel {
  V p, n;
  float radius;
};
extern "C" void bake(int count, V *pos, V *normal, int nlights, Light *lamps,
                     Panel *panels, V *out) {
  V suns[] = {V{-.68, 1.27, .67}.unit(), V{.9, .49, .33}.unit(),
              V{.98, .51, -1}.unit()};
  V sun[] = {{1.38, 1.25, 1.05}, {1.48, .60, .24}, {.07, .10, .19}};
  V sky[] = {{.62, .75, .95}, {.45, .31, .34}, {.093, .126, .226}};
  V fill[] = {{.255, .24, .228}, {.22, .123, .108}, {.034, .04, .064}};
  V dirs[96];
  for (int k = 0; k < 96; k++) {
    float y = (k + .5) / 48 - 1, a = k * 2.399963, r = sqrtf(1 - y * y);
    dirs[k] = {cosf(a) * r, y, sinf(a) * r};
  }
#pragma omp parallel for schedule(dynamic, 256)
  for (int j = 0; j < count; j++) {
    auto n = normal[j], p = pos[j] + n * .026f;
    V *t = out + 9 * j;
    float occ = 0, day = 0, all = 0;
    for (int k = 0; k < 96; k++) {
      V d = dirs[k];
      float s = n.dot(d);
      if (s <= 0)
        continue;
      all += s;
      RTCRayHit h{};
      h.ray = ray(p, d, 90);
      h.hit.geomID = RTC_INVALID_GEOMETRY_ID;
      rtcIntersect1(scene, &h);
      float f = h.ray.tfar;
      occ += s * f / (f + 1.35);
      day += s * (d.y > 0 ? 1 : .14) * f / (f + 11);
    }
    occ /= all;
    day /= all;
    float ao = .11 + .89 * occ * occ;
    for (int k = 0; k < 3; k++) {
      V d = suns[k];
      float s = std::max(0.f, d.dot(n));
      if (s > 0 && !freeRay(p, d, 180))
        s = 0;
      t[k] = fill[k] * ao + sky[k] * (.16f * ao + .84f * day) * ao + sun[k] * s;
      t[k + 5] = d * (.55f * s) + V{0, .28f * day, 0};
    }
    V a = {0, 0, 0}, dir = a;
    for (int k = 0; k < nlights; k++) {
      V v = lamps[k].p - p;
      float f = v.dot(v);
      if (f > 185)
        continue;
      float r = sqrtf(f);
      v = v.unit();
      float s = std::max(0.f, n.dot(v));
      float w = lamps[k].watts * (.14 + .86 * s) * (1 - f / 185) / (1.1 + f);
      if (!freeRay(p, v, r - .3))
        w *= .09;
      a = a + lamps[k].rgb * w;
      dir = dir + v * w;
    }
    t[3] = a * ao;
    t[8] = dir * (.72 / (.6 + dir.len()));
    float val = 0;
    for (int k = 0; k < 3; k++) {
      V v = panels[k].p - p;
      float r = v.len(), w = panels[k].radius;
      if (r > w * 4)
        continue;
      v = v.unit();
      float c = -panels[k].n.dot(v);
      if (c < 0)
        continue;
      float s =
          (.09f + .91f * std::max(0.f, n.dot(v))) * c * w * w / (r * r + w * w);
      if (s > .001 && freeRay(p, v, r - .1))
        val += s;
    }
    t[4] = V{1, 1, 1} * (val * .84 * ao);
  }
}
