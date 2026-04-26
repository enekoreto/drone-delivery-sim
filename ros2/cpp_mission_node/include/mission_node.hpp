#pragma once

#include <geometry_msgs/msg/point.hpp>
#include <rclcpp/rclcpp.hpp>
#include <std_msgs/msg/string.hpp>

#include <string>

namespace px4_delivery
{

class MissionNode : public rclcpp::Node
{
public:
  MissionNode();

private:
  void handle_mission_command(const std_msgs::msg::String::SharedPtr msg);
  void publish_offboard_command(const std::string & command);
  void handle_telemetry_point(const geometry_msgs::msg::Point::SharedPtr msg);

  rclcpp::Subscription<std_msgs::msg::String>::SharedPtr mission_command_sub_;
  rclcpp::Subscription<geometry_msgs::msg::Point>::SharedPtr telemetry_sub_;
  rclcpp::Publisher<std_msgs::msg::String>::SharedPtr offboard_command_pub_;
  std::string mission_state_;
};

}  // namespace px4_delivery
