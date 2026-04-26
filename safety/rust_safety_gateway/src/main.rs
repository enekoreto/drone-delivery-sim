use rust_safety_gateway::{Command, CommandFilter, Coordinate, MissionContext, MissionPolicy, SafetyConfig};

fn main() {
    let policy = MissionPolicy::new(SafetyConfig::default());
    let filter = CommandFilter::new(policy);
    let context = MissionContext {
        current_battery_percent: 100.0,
        package_weight_kg: 1.0,
    };
    let decision = filter.evaluate(
        &Command::GoTo {
            coordinate: Coordinate {
                latitude: 47.397742,
                longitude: 8.545594,
            },
            altitude_m: 35.0,
        },
        &context,
    );
    println!("safety decision: {:?}", decision);
}
