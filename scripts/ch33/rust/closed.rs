struct Lane {
    name: String,
}

fn main() {
    let lane = Lane { name: String::from("lane 3") };
    drop(lane); // the lane is closed
    println!("test {}", lane.name); // and used again
}
