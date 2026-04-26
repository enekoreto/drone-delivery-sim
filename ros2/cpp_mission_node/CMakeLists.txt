cmake_minimum_required(VERSION 3.8)
project(cpp_mission_node)

if(CMAKE_COMPILER_IS_GNUCXX OR CMAKE_CXX_COMPILER_ID MATCHES "Clang")
  add_compile_options(-Wall -Wextra -Wpedantic)
endif()

find_package(ament_cmake REQUIRED)
find_package(rclcpp REQUIRED)
find_package(std_msgs REQUIRED)
find_package(geometry_msgs REQUIRED)

include_directories(include)

add_executable(mission_node
  src/mission_node.cpp
  src/telemetry_subscriber.cpp
  src/command_publisher.cpp
)
ament_target_dependencies(mission_node rclcpp std_msgs geometry_msgs)

install(TARGETS mission_node DESTINATION lib/${PROJECT_NAME})
install(DIRECTORY include/ DESTINATION include)

ament_package()
