use std::io::{self, Write};

fn main() -> io::Result<()> {
    let mut out = io::stdout().lock();
    for size in [0u16, 1, 2, 7, 8, 9, 15, 16, 17, 31, 32, 63, 128, 219, 1024] {
        let input: Vec<u8> = (0..size).map(|i| (u32::from(i) * 193 + 127) as u8).collect();
        out.write_all(&size.to_le_bytes())?;
        out.write_all(&input)?;
        out.write_all(&iroha_zkp_poseidon::poseidon::hash_bytes(&input))?;
    }
    Ok(())
}
