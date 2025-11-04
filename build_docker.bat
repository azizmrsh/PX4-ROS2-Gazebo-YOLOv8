@echo off
echo ===============================================
echo       بناء صورة Docker محلياً
echo ===============================================
echo.

echo هذا سيستغرق وقتاً طويلاً (30-60 دقيقة)
echo هل تريد المتابعة؟ (Y/N)
set /p choice="اختر: "

if /i "%choice%"=="Y" (
    echo بدء بناء الصورة...
    docker build -t px4_ros2_gazebo_yolov8_image .
    echo.
    echo تم بناء الصورة بنجاح!
    echo يمكنك الآن تشغيل المشروع باستخدام run_project_local.bat
) else (
    echo تم إلغاء العملية
)

pause