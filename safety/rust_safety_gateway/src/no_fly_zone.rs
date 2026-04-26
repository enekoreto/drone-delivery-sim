use crate::mission_policy::Coordinate;

const EARTH_RADIUS_M: f64 = 6_371_000.0;

#[derive(Debug, Clone)]
pub struct CircularNoFlyZone {
    pub center: Coordinate,
    pub radius_m: f64,
    pub name: String,
}

#[derive(Debug, Clone)]
pub struct NoFlyZonePolicy {
    zones: Vec<CircularNoFlyZone>,
}

impl NoFlyZonePolicy {
    pub fn new(zones: Vec<CircularNoFlyZone>) -> Self {
        Self { zones }
    }

    pub fn demo() -> Self {
        Self::new(vec![CircularNoFlyZone {
            center: Coordinate {
                latitude: 47.401742,
                longitude: 8.549594,
            },
            radius_m: 120.0,
            name: "demo-school-zone".to_string(),
        }])
    }

    pub fn validate(&self, coordinate: Coordinate) -> Result<(), String> {
        for zone in &self.zones {
            if haversine_distance_m(coordinate, zone.center) <= zone.radius_m {
                return Err(format!("command target is inside no-fly zone {}", zone.name));
            }
        }
        Ok(())
    }
}

fn haversine_distance_m(a: Coordinate, b: Coordinate) -> f64 {
    let lat1 = a.latitude.to_radians();
    let lat2 = b.latitude.to_radians();
    let dlat = (b.latitude - a.latitude).to_radians();
    let dlon = (b.longitude - a.longitude).to_radians();
    let h = (dlat / 2.0).sin().powi(2) + lat1.cos() * lat2.cos() * (dlon / 2.0).sin().powi(2);
    2.0 * EARTH_RADIUS_M * h.sqrt().asin()
}
