#[derive(Debug, Clone)]
pub struct BatteryPolicy {
    reserve_percent: f64,
}

impl BatteryPolicy {
    pub fn new(reserve_percent: f64) -> Self {
        Self { reserve_percent }
    }

    pub fn validate(&self, current_percent: f64, estimated_usage_percent: f64) -> Result<(), String> {
        if current_percent - estimated_usage_percent >= self.reserve_percent {
            Ok(())
        } else {
            Err(format!(
                "battery reserve would be insufficient: current {:.1}%, estimated use {:.1}%, reserve {:.1}%",
                current_percent, estimated_usage_percent, self.reserve_percent
            ))
        }
    }
}
