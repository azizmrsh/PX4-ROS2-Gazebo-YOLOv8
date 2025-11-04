# دليل التثبيت المباشر على ويندوز باستخدام WSL2

## المتطلبات المسبقة

### 1. تفعيل WSL2
```powershell
# في PowerShell كـ Administrator
wsl --install
# أعد تشغيل الكمبيوتر

# ثبت Ubuntu
wsl --install -d Ubuntu-22.04
```

### 2. إعداد البيئة في Ubuntu
```bash
# تحديث النظام
sudo apt update && sudo apt upgrade -y

# تثبيت الأدوات الأساسية
sudo apt install -y git curl wget build-essential
```

## خطوات التثبيت الكاملة

### 1. إنشاء بيئة Python الافتراضية
```bash
# إنشاء البيئة
python3 -m venv ~/px4-venv

# تفعيل البيئة
source ~/px4-venv/bin/activate
```

### 2. استنساخ المشروع
```bash
cd ~
git clone https://github.com/monemati/PX4-ROS2-Gazebo-YOLOv8.git
```

### 3. تثبيت PX4
```bash
cd ~
git clone https://github.com/PX4/PX4-Autopilot.git --recursive
bash ./PX4-Autopilot/Tools/setup/ubuntu.sh
cd PX4-Autopilot/
make px4_sitl
```

### 4. تثبيت ROS 2 Humble
```bash
sudo apt update && sudo apt install locales
sudo locale-gen en_US en_US.UTF-8
sudo update-locale LC_ALL=en_US.UTF-8 LANG=en_US.UTF-8
export LANG=en_US.UTF-8
sudo apt install software-properties-common
sudo add-apt-repository universe
sudo apt update && sudo apt install curl -y
sudo curl -sSL https://raw.githubusercontent.com/ros/rosdistro/master/ros.key -o /usr/share/keyrings/ros-archive-keyring.gpg
echo "deb [arch=$(dpkg --print-architecture) signed-by=/usr/share/keyrings/ros-archive-keyring.gpg] http://packages.ros.org/ros2/ubuntu $(. /etc/os-release && echo $UBUNTU_CODENAME) main" | sudo tee /etc/apt/sources.list.d/ros2.list > /dev/null
sudo apt update && sudo apt upgrade -y
sudo apt install ros-humble-desktop
sudo apt install ros-dev-tools
source /opt/ros/humble/setup.bash && echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
pip install --user -U empy pyros-genmsg setuptools
```

### 5. إعداد Micro XRCE-DDS Agent & Client
```bash
cd ~
git clone https://github.com/eProsima/Micro-XRCE-DDS-Agent.git
cd Micro-XRCE-DDS-Agent
mkdir build
cd build
cmake ..
make
sudo make install
sudo ldconfig /usr/local/lib/
```

### 6. بناء مساحات عمل ROS 2
```bash
# مساحة عمل الاستشعار
mkdir -p ~/ws_sensor_combined/src/
cd ~/ws_sensor_combined/src/
git clone https://github.com/PX4/px4_msgs.git
git clone https://github.com/PX4/px4_ros_com.git
cd ..
source /opt/ros/humble/setup.bash
colcon build

# مساحة عمل التحكم
mkdir -p ~/ws_offboard_control/src/
cd ~/ws_offboard_control/src/
git clone https://github.com/PX4/px4_msgs.git
git clone https://github.com/PX4/px4_ros_com.git
cd ..
source /opt/ros/humble/setup.bash
colcon build
```

### 7. تثبيت المكتبات Python
```bash
pip install mavsdk
pip install aioconsole
pip install pygame
pip install opencv-python
pip install ultralytics
sudo apt install ros-humble-ros-gzgarden
```

### 8. الإعدادات الإضافية
```bash
# إضافة الإعدادات لـ bashrc
echo "source /opt/ros/humble/setup.bash" >> ~/.bashrc
echo "export GZ_SIM_RESOURCE_PATH=~/.gz/models" >> ~/.bashrc

# نسخ النماذج
cp -r ~/PX4-ROS2-Gazebo-YOLOv8/models/* ~/.gz/models/

# نسخ العالم الافتراضي
cp ~/PX4-ROS2-Gazebo-YOLOv8/worlds/default.sdf ~/PX4-Autopilot/Tools/simulation/gz/worlds/

# تعديل زاوية الكاميرا
sed -i 's|<pose>.12 .03 .242 0 0 0</pose>|<pose>.15 .029 .21 0 0.7854 0</pose>|' ~/PX4-Autopilot/Tools/simulation/gz/models/x500_depth/model.sdf
```

## تشغيل المشروع

### الطريقة الأولى: التحكم بالكيبورد
افتح 5 نوافذ terminal مختلفة:

```bash
# Terminal 1: Micro XRCE Agent
cd ~/Micro-XRCE-DDS-Agent
MicroXRCEAgent udp4 -p 8888

# Terminal 2: PX4 Simulator
cd ~/PX4-Autopilot
PX4_SYS_AUTOSTART=4002 PX4_GZ_MODEL_POSE="268.08,-128.22,3.86,0.00,0,-0.7" PX4_GZ_MODEL=x500_depth ./build/px4_sitl_default/bin/px4

# Terminal 3: ROS Image Bridge
ros2 run ros_gz_image image_bridge /camera

# Terminal 4: YOLO Detection
source ~/px4-venv/bin/activate
cd ~/PX4-ROS2-Gazebo-YOLOv8
python3 uav_camera_det.py

# Terminal 5: Keyboard Control
source ~/px4-venv/bin/activate
cd ~/PX4-ROS2-Gazebo-YOLOv8
python3 keyboard-mavsdk-test.py
```

### الطريقة الثانية: التحكم بـ ROS 2
نفس الطريقة الأولى لكن في Terminal 5:
```bash
cd ~/ws_offboard_control
source /opt/ros/humble/setup.bash
source install/local_setup.bash
ros2 run px4_ros_com offboard_control
```

## ملاحظات للتشغيل على ويندوز
- قد تحتاج X Server لعرض النوافذ الرسومية
- تأكد من إعداد DISPLAY variable بشكل صحيح
- بعض المكتبات قد تحتاج إعدادات إضافية للعمل مع WSL2