use iroha_allocation::AllocationBudget;
use iroha_data_model::{
    block::consensus::ExecWitness,
    sumeragi_finality::{NativeLaneStateProof, SUMERAGI_LANE_STATE_WITNESS_KEY},
};
use std::{env, fs, io::{self, Write}};

fn main() {
    let mut args = env::args().skip(1);
    let data = fs::read(args.next().unwrap()).unwrap();
    let mut witness: ExecWitness = norito::decode_canonical(&data).unwrap();
    let target = witness.writes.iter().position(|r| r.key == SUMERAGI_LANE_STATE_WITNESS_KEY).unwrap();
    let other = witness.writes.iter().position(|r| r.key != SUMERAGI_LANE_STATE_WITNESS_KEY).unwrap();
    match args.next().unwrap().as_str() {
        "original" => {}
        "reverse" => witness.writes.reverse(),
        "overwrite" => {
            let mut extra = witness.writes[other].clone();
            extra.value = vec![1, 2, 3];
            witness.writes.push(extra);
        }
        "single" => witness.writes = vec![witness.writes[target].clone()],
        "duplicate" => witness.writes.push(witness.writes[target].clone()),
        "absent" => { witness.writes.remove(target); }
        _ => panic!("unknown projection"),
    }
    let mut out = io::stdout().lock();
    if let Ok(proof) = NativeLaneStateProof::from_witness(&witness, &AllocationBudget::new(1_000_000)) {
        out.write_all(proof.computed_root().unwrap().as_ref()).unwrap();
        out.write_all(&norito::encode_canonical(&proof).unwrap()).unwrap();
    }
}
