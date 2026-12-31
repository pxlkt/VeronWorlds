from plan import *

load(p)


def check():
    # Check every seat against the scene and cast to the screens from their rows.
    info = json.load(open("world.json"))
    N = 0
    failed = []
    for i, row in enumerate(rows):
        angle = row["turn"]
        for A in row["at"]:
            x, z = A
            y = next(
                f["height"]
                for f in info["floors"][::-1]
                if f["area"][0][0] <= x <= f["area"][1][0]
                and f["area"][0][1] <= z <= f["area"][1][1]
            )
            q = np.array([x, y + 1.19, z]) / S + [0, -2.5, 1300]
            N += 1
            d = np.array([[0, 1, 0], [1, 0, 0], [-1, 0, 0], [0, 0, 1], [0, 0, -1]])
            j, r = cast(q, d)
            if min(r[:, 2]) < 1.4:
                failed.append(N)
                print(
                    "clip",
                    N,
                    q,
                    [
                        (str(m[idx]), round(float(dist), 1))
                        for idx, dist in zip(j, r[:, 2])
                    ],
                )
            if i > 7:
                continue
            X, Y, Z, w, a = screens[row["part"]]
            targets = np.array([X, Y, Z]) + np.array(
                [
                    [u * w, v * w * 9 / 16, 0]
                    for u in np.linspace(-0.498, 0.498, 25)
                    for v in np.linspace(-0.498, 0.498, 15)
                ]
            ) @ rot(a)
            j, r = cast(q, targets - q)
            if min(r[:, 2]) < 0.999:
                failed.append((N, [str(k) for k in m[j[r[:, 2] < 0.999]]]))
    print("Total seats", N, "Blocked sight lines from viewing seats", failed)
    assert N == 68 and not failed


if __name__ == "__main__":
    check()
