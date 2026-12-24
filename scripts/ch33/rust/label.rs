// The copy loop of tagread 2.3, with the same mistake.
fn main() {
    let scan = "NORTH DOCK, GATE FOUR, HALL TWO, CVL".as_bytes();
    let mut dest = [0u8; 32];

    for i in 0..scan.len() {
        dest[i] = scan[i]; // nobody compares the lengths
    }
    println!("lane 3  {}", String::from_utf8_lossy(&dest));
}
