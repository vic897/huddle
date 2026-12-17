@echo off
cd /d C:\Users\Vinay\Desktop\Huddle-Dev\huddle-backend
set DB_USERNAME=postgres
set DB_PASSWORD=123456789
set SPRING_DATASOURCE_URL=jdbc:postgresql://127.0.0.1:5432/huddle
set EMAIL_DEV_MODE=true
set JWT_SECRET=huddle-super-secret-development-jwt-token-key-256bit-min
mvn spring-boot:run
