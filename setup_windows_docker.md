# دليل تشغيل المشروع على ويندوز باستخدام Docker

## المتطلبات المسبقة

### 1. تثبيت Docker Desktop لويندوز
- حمل وثبت [Docker Desktop](https://www.docker.com/products/docker-desktop/)
- تأكد من أن WSL 2 مفعل
- أعد تشغيل الكمبيوتر بعد التثبيت

### 2. تثبيت X Server لعرض النوافذ الرسومية
- حمل وثبت [VcXsrv Windows X Server](https://sourceforge.net/projects/vcxsrv/)
- أو استخدم [GWSL من Microsoft Store](https://www.microsoft.com/store/productId/9NL6KD1H33V3)

## خطوات التشغيل

### الخطوة 1: إعداد X Server
1. شغل VcXsrv أو GWSL
2. اختر الإعدادات التالية:
   - Display number: 0
   - Start no client
   - Clipboard: مفعل
   - Native opengl: مفعل
   - Disable access control: مفعل

### الخطوة 2: تشغيل المشروع
1. افتح PowerShell كـ Administrator
2. انتقل لمجلد المشروع:
   ```powershell
   cd "c:\Users\MSI\Desktop\projocts\PX4-ROS2-Gazebo-YOLOv8"
   ```

3. اسحب الصورة الجاهزة (الطريقة السريعة):
   ```powershell
   docker pull monemati/px4_ros2_gazebo_yolov8
   ```

4. أو بناء الصورة محلياً:
   ```powershell
   docker build -t px4_ros2_gazebo_yolov8_image .
   ```

### الخطوة 3: تشغيل الحاوية
```powershell
# الحصول على عنوان IP للجهاز
$env:DISPLAY = "host.docker.internal:0.0"

# تشغيل الحاوية
docker run --privileged -it `
  --gpus all `
  -e NVIDIA_DRIVER_CAPABILITIES=all `
  -e NVIDIA_VISIBLE_DEVICES=all `
  -e DISPLAY=$env:DISPLAY `
  -e QT_X11_NO_MITSHM=1 `
  --network=host `
  --ipc=host `
  --shm-size=2gb `
  --rm `
  --name px4_ros2_gazebo_yolov8_container `
  monemati/px4_ros2_gazebo_yolov8
```

### الخطوة 4: استخدام الطائرة
بعد تشغيل الحاوية ستفتح عدة نوافذ:
1. **نافذة Gazebo**: محاكي الطائرة والبيئة
2. **نافذة YOLO Detection**: عرض كشف الأشياء
3. **نافذة pygame**: للتحكم بالكيبورد

#### أزرار التحكم:
- **R**: تشغيل المحركات (Arm)
- **WASD**: الحركة الأساسية
- **أسهم الاتجاه**: الحركة الدقيقة
- **W/S**: الصعود/الهبوط
- **A/D**: الدوران يميناً/يساراً
- **L**: الهبوط (Land)

## ملاحظات مهمة
- تأكد من أن Docker Desktop يعمل
- تأكد من أن X Server يعمل قبل تشغيل الحاوية
- إذا لم تظهر النوافذ، تحقق من إعدادات الجدار الناري
- المشروع يحتاج كرت رسومات قوي لأفضل أداء