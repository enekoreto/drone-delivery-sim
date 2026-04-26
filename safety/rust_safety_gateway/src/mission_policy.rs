use crate::battery_policy::BatteryPolicy;
use crate::no_fly_zone::NoFlyZonePolicy;

#[derive(Debug, Clone, Copy, PartialEq)]
pub struct Coordinate {
    pub latitude: f64,
    pub longitude: f64,
}

impl Coordinate {
    pub fn is_valid(&self) -> bool {
        (-90.0..=90.0).contains(&self.latitude) && (-180.0..=180.0).contains(&self.longitude)
    }
}

#[derive(Debug, Clone)]
pub struct SafetyConfig {
    pub max_payload_kg: f64,
    pub min_altitude_m: f64,
    pub max_altitude_m: f64,
    pub reserve_battery_percent: f64,
    pub estimated_command_usage_percent: f64,
}

impl Default for SafetyConfig {
    fn default() -> Self {
        Self {
            max_payload_kg: 2.5,
            min_altitude_m: 5.0,
            max_altitude_m: 120.0,
            reserve_battery_percent: 20.0,
            estimated_command_usage_percent: 8.0,
        }
    }
}

#[derive(Debug, Clone, Copy)]
pub struct MissionContext {
    pub current_battery_percent: f64,
    pub package_weight_kg: f64,
}

#[derive(Debug, Clone)]
pub struct MissionPolicy {
    pub config: SafetyConfig,
    pub battery_policy: BatteryPolicy,
    pub no_fly_zone_policy: NoFlyZonePolicy,
}

impl MissionPolicy {
    pub fn new(config: SafetyConfig) -> Self {
        Self {
            battery_policy: BatteryPolicy::new(config.reserve_battery_percent),
            no_fly_zone_policy: NoFlyZonePolicy::demo(),
            config,
        }
    }

    pub fn validate_payload(&self, package_weight_kg: f64) -> Result<(), String> {
        if package_weight_kg <= self.config.max_payload_kg {
            Ok(())
        } else {
            Err(format!(
                "payload {:.2} kg exceeds configured limit {:.2} kg",
                package_weight_kg, self.config.max_payload_kg
            ))
        }
    }

    pub fn validate_altitude(&self, altitude_m: f64) -> Result<(), String> {
        if (self.config.min_altitude_m..=self.config.max_altitude_m).contains(&altitude_m) {
            Ok(())
        } else {
            Err(format!(
                "altitude {:.1} m is outside safe range {:.1}-{:.1} m",
                altitude_m, self.config.min_altitude_m, self.config.max_altitude_m
            ))
        }
    }

    pub fn validate_coordinate(&self, coordinate: Coordinate) -> Result<(), String> {
        if !coordinate.is_valid() {
            return Err("coordinate is outside valid latitude/longitude bounds".to_string());
        }
        self.no_fly_zone_policy.validate(coordinate)
    }
}
