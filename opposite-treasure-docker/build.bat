@echo off

echo === DOCKER STOP ===
docker compose down


cd /d .. || exit /b 1
cd /d opposite-treasure-service || exit /b 1

echo === PACKAGE ===
call mvn clean package || exit /b %errorlevel%

echo === BUILD IMAGE ===
call mvn spring-boot:build-image -Dspring-boot.build-image.imageName=ghcr.io/onotoliy/opposite-treasure-service:master  || exit /b %errorlevel%


cd /d .. || exit /b 1
cd /d opposite-treasure-docker || exit /b 1

echo === DOCKER START ===
docker compose up -d || exit /b %errorlevel%

echo Все команды выполнены успешно.