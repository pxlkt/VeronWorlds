#[cfg(test)]
#[test]
fn station_square_routes() {
    use crate::environment::World;
    let w = World::all().find(|w| w.name() == "Station Square").unwrap();
    let plan = w.plan();
    let ground = &plan.ground;
    for (i, s) in plan.seats.iter().enumerate() {
        let f = w.seat_frame(i);
        let up = Walk::begin(ground, f, s.eye, STANDS).to;
        let c = ground
            .clear(up, ground.floor(up) + STANDS, &lift::NONE)
            .unwrap();
        let d = (s.eye[0] - up[0]).hypot(s.eye[2] - up[1]);
        println!(
            "seat {}{} {:.3} {:.3} {:.3} {:.3}",
            s.row,
            s.number,
            up[0],
            up[1],
            ground.floor(up),
            d
        );
        assert!((up[0] - c[0]).hypot(up[1] - c[1]) < 0.001 && d > 0.18 && d < 1.4);
    }
    let routes =
        std::path::PathBuf::from(std::env::var_os("VERON_WORLDS").unwrap()).join("routes.txt");
    let routes = std::fs::read_to_string(routes).unwrap();
    assert_eq!(routes.lines().count(), 18);
    assert_eq!(plan.seats.len(), 68);
    for line in routes.lines() {
        let mut bits = line.split_whitespace();
        let name = bits.next().unwrap();
        let pts: Vec<f32> = bits.map(|s| s.parse().unwrap()).collect();
        let mut now = [pts[0], pts[1]];
        for to in pts.chunks_exact(2).skip(1) {
            let a = now;
            let steps = ((to[0] - a[0]).hypot(to[1] - a[1]) / 0.045_f32).ceil() as i32;
            for j in 1..=steps {
                let b = [0, 1].map(|k| a[k] + (to[k] - a[k]) * j as f32 / steps as f32);
                let next = ground
                    .stride(now, b, (ground.floor(now) + STANDS, 0.), &lift::NONE)
                    .unwrap_or_else(|| panic!("blocked {name} {now:?} -> {b:?}"));
                assert!(
                    (next[0] - b[0]).hypot(next[1] - b[1]) < 0.16,
                    "{name} {now:?} -> {b:?} got {next:?}"
                );
                now = next;
            }
        }
        println!("walked {name}");
    }
}
