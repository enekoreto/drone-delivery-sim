#include "mission_node.hpp"

namespace px4_delivery
{

void MissionNode::handle_telemetry_point(const geometry_msgs::msg::Point::SharedPtr msg)
{
  // TODO: Replace geometry_msgs::Point with PX4 uORB-derived messages exposed through uXRCE-DDS.
  // TODO: Map vehicle_local_position, vehicle_global_position, battery_status, and vehicle_status.
  RCLCPP_DEBUG(
    get_logger(),
    "Telemetry position x=%.2f y=%.2f z=%.2f",
    msg->x,
    msg->y,
    msg->z);
}

}  // namespace px4_delivery
