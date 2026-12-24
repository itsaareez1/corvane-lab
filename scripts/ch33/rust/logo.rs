// The size calculation of logo 1.2, with the same mistake.
fn main() {
    let args: Vec<u16> =
        std::env::args().skip(1).map(|a| a.parse().unwrap()).collect();
    let (width, height) = (args[0], args[1]);

    let size = width * height;
    println!("{width} x {height} = {size}");
    let mut dots = vec![b' '; size as usize];
    dots[299] = b'#';
    println!("dot 299 written");
}
