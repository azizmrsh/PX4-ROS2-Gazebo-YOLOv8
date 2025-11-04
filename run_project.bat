@echo off
echo ===============================================
echo       PX4-ROS2-Gazebo-YOLOv8 Launcher
echo ===============================================
echo.

echo تحقق من متطلبات التشغيل...
echo 1. هل Docker Desktop يعمل؟
echo 2. هل X Server يعمل (VcXsrv أو GWSL)؟
echo.
pause

echo إعداد متغيرات البيئة...
set DISPLAY=host.docker.internal:0.0

echo تشغيل المشروع...
docker run --privileged -it ^
  --gpus all ^
  -e NVIDIA_DRIVER_CAPABILITIES=all ^
  -e NVIDIA_VISIBLE_DEVICES=all ^
  -e DISPLAY=%DISPLAY% ^
  -e QT_X11_NO_MITSHM=1 ^
  --network=host ^
  --ipc=host ^
  --shm-size=2gb ^
  --rm ^
  --name px4_ros2_gazebo_yolov8_container ^
  monemati/px4_ros2_gazebo_yolov8

echo.
echo تم إيقاف المشروع
pause