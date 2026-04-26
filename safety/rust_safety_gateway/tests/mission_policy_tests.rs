use rust_safety_gateway::{Command, CommandFilter, Coordinate, MissionContext, MissionPolicy, SafetyConfig, SafetyDecision};

fn filter() -> CommandFilter {
    CommandFilter::new(MissionPolicy::new(SafetyConfig::default()))
}

fn context() -> MissionContext {
    MissionContext {
        current_battery_percent: 100.0,
        package_weight_kg: 1.0,
    }
}

#[test]
fn allows_safe_goto_command() {
    let decision = filter().evaluate(
        &Command::GoTo {
            coordinate: Coordinate {
                latitude: 47.397742,
                longitude: 8.545594,
            },
            altitude_m: 35.0,
        },
        &context(),
    );
    assert_eq!(decision, SafetyDecision::Allow);
}

#[test]
fn rejects_invalid_coordinates() {
    let decision = filter().evaluate(
        &Command::GoTo {
            coordinate: Coordinate {
                latitude: 100.0,
                longitude: 8.545594,
            },
            altitude_m: 35.0,
        },
        &context(),
    );
    assert!(matches!(decision, SafetyDecision::Reject { .. }));
}

#[test]
fn rejects_unsafe_altitude() {
    let decision = filter().evaluate(&Command::Takeoff { altitude_m: 180.0 }, &context());
    assert!(matches!(decision, SafetyDecision::Reject { .. }));
}

#[test]
fn rejects_low_battery() {
    let low_battery = MissionContext {
        current_battery_percent: 25.0,
        package_weight_kg: 1.0,
    };
    let decision = filter().evaluate(&Command::Arm, &low_battery);
    assert!(matches!(decision, SafetyDecision::Reject { .. }));
}

#[test]
fn rejects_overweight_payload() {
    let overloaded = MissionContext {
        current_battery_percent: 100.0,
        package_weight_kg: 3.5,
    };
    let decision = filter().evaluate(&Command::Arm, &overloaded);
    assert!(matches!(decision, SafetyDecision::Reject { .. }));
}

#[test]
fn rejects_no_fly_zone_target() {
    let decision = filter().evaluate(
        &Command::GoTo {
            coordinate: Coordinate {
                latitude: 47.401742,
                longitude: 8.549594,
            },
            altitude_m: 35.0,
        },
        &context(),
    );
    assert!(matches!(decision, SafetyDecision::Reject { .. }));
}
