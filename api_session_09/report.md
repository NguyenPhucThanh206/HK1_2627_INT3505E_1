# Session 09 — API Versioning

**SV:** Nguyễn Thành — 24021629

---

## Practice 1: URI Path Versioning

### GET /api/v1/users/1 (Sunset header)
![alt text](<Screenshot 2026-11-23 211425.png>)

### GET /api/v2/users/1
![alt text](<Screenshot 2026-11-23 211904.png>)

### POST /api/v2/users
![alt text](<Screenshot 2026-11-23 213811.png>)

### GET user vừa tạo
![alt text](<Screenshot 2026-11-23 213830.png>)

---

## Practice 2:
### Không gửi header
![alt text](image.png)

### Chỉ định rõ version 1
![alt text](image-2.png)

### Dùng dated version 2024-06-20
![alt text](image-3.png)

### Gửi version lạ 99
![alt text](image-4.png)

---

## Practice 3:
### Gọi API trước thời điểm Sunset
![alt text](image-5.png)

### Gọi API sau thời điểm Sunset
![alt text](image-6.png)

---

## Practice 4:
### Case 1: Ưu tiên cao nhất — Header
![alt text](image-7.png)

### Case 2: Tài khoản trong Allow-list
![alt text](image-8.png)

### Case 3: Tài khoản thường khi V2_PERCENT = 5
![alt text](image-9.png)

### Case 4: Tăng tỷ lệ Rollout V2_PERCENT = 100
![alt text](image-10.png)