#include "mission_node.hpp"

namespace px4_delivery
{

MissionNode::MissionNode()
: Node("px4_delivery_mission_node"), mission_state_("IDLE")
{
  mission_command_sub_ = create_subscription<std_msgs::msg::String>(
    "delivery/mission_command",
    10,
    std::bind(&MissionNode::handle_mission_command, this, std::placeholders::_1));

  telemetry_sub_ = create_subscription<geometry_msgs::msg::Point>(
    "delivery/telemetry_position",
    10,
    std::bind(&MissionNode::handle_telemetry_point, this, std::placeholders::_1));

  offboard_command_pub_ = create_publisher<std_msgs::msg::String>("px4/offboard_command", 10);

  RCLCPP_INFO(get_logger(), "PX4 delivery mission node started");
}

void MissionNode::handle_mission_command(const std_msgs::msg::String::SharedPtr msg)
{
  mission_state_ = msg->data;
  RCLCPP_INFO(get_logger(), "Mission transition: %s", mission_state_.c_str());
  publish_offboard_command(msg->data);
}

}  // namespace px4_delivery

int main(int argc, char ** argv)
{
  rclcpp::init(argc, argv);
  rclcpp::spin(std::make_shared<px4_delivery::MissionNode>());
  rclcpp::shutdown();
  return 0;
}
