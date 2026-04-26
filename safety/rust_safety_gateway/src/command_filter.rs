use crate::mission_policy::{Coordinate, MissionContext, MissionPolicy};

#[derive(Debug, Clone, Copy)]
pub enum Command {
    Arm,
    Takeoff { altitude_m: f64 },
    GoTo { coordinate: Coordinate, altitude_m: f64 },
    Land,
    ReturnToLaunch,
    Cancel,
}

#[derive(Debug, Clone, PartialEq)]
pub enum SafetyDecision {
    Allow,
    Reject { reasons: Vec<String> },
}

#[derive(Debug, Clone)]
pub struct CommandFilter {
    policy: MissionPolicy,
}

impl CommandFilter {
    pub fn new(policy: MissionPolicy) -> Self {
        Self { policy }
    }

    pub fn evaluate(&self, command: &Command, context: &MissionContext) -> SafetyDecision {
        let mut reasons = Vec::new();
        push_if_err(&mut reasons, self.policy.validate_payload(context.package_weight_kg));
        push_if_err(
            &mut reasons,
            self.policy
                .battery_policy
                .validate(context.current_battery_percent, self.policy.config.estimated_command_usage_percent),
        );

        match *command {
            Command::Arm | Command::Land | Command::ReturnToLaunch | Command::Cancel => {}
            Command::Takeoff { altitude_m } => {
                push_if_err(&mut reasons, self.policy.validate_altitude(altitude_m));
            }
            Command::GoTo {
                coordinate,
                altitude_m,
            } => {
                push_if_err(&mut reasons, self.policy.validate_altitude(altitude_m));
                push_if_err(&mut reasons, self.policy.validate_coordinate(coordinate));
            }
        }

        if reasons.is_empty() {
            SafetyDecision::Allow
        } else {
            SafetyDecision::Reject { reasons }
        }
    }
}

fn push_if_err(reasons: &mut Vec<String>, result: Result<(), String>) {
    if let Err(reason) = result {
        reasons.push(reason);
    }
}
