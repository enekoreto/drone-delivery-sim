#include "mission_node.hpp"

namespace px4_delivery
{

void MissionNode::publish_offboard_command(const std::string & command)
{
  // TODO: Configure uXRCE-DDS agent and px4_msgs before publishing real PX4 commands.
  // TODO: Publish OffboardControlMode at the PX4-required rate before switching to offboard.
  // TODO: Convert delivery waypoints into TrajectorySetpoint messages.
  // TODO: Publish VehicleCommand for arm, takeoff, land, RTL, and mode switching.
  auto msg = std_msgs::msg::String();
  msg.data = "PX4_OFFBOARD_PLACEHOLDER:" + command;
  offboard_command_pub_->publish(msg);
}

}  // namespace px4_delivery
