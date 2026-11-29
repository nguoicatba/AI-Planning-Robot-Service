;; =====================================================================
;; Domain: robot-nha-hang  —  robot dịch vụ trong nhà hàng (11 hành động)
;; Vòng đời 1 lượt khách: đón -> xếp bàn -> nhận order -> lấy đồ ăn ở bếp
;;   hoặc lấy đồ uống ở quầy bar -> phục vụ ;
;;   bàn khách cũ: dọn bát -> trả bát ở khu rửa -> lau bàn.
;; Robot có khay nhiều ngăn (mỗi ngăn chứa 1 món HOẶC 1 chồng bát bẩn)
;; và pin có mức (mỗi bước đi tốn 1 mức, về trạm sạc để nạp đầy).
;; Bản đồ là lưới ô vuông: mỗi `cho` là một ô sàn, robot tương tác với vật ở ô kề bên.
;; Mức trừu tượng: bỏ điều hướng chi tiết, tránh người, giao tiếp với khách.
;; =====================================================================
(define (domain robot-nha-hang)
  (:requirements :strips :typing)
  (:types robot cho ban khach mon ngan muc-pin)

  (:predicates
    ;; --- tĩnh (bản đồ, cấu hình) ---
    (noi ?c1 ?c2 - cho)                 ; hai ô sàn kề nhau (4 hướng)
    (la-cua ?c - cho)                   ; ô sát cửa ra vào (đón khách)
    (la-khu-rua ?c - cho)               ; ô sát khu rửa bát
    (la-tram-sac ?c - cho)              ; ô sát trạm sạc
    (ban-tai ?b - ban ?c - cho)         ; ô c sát bàn b (phục vụ bàn từ ô này)
    (la-bep ?c - cho)                   ; ô sát bếp (lấy đồ ăn)
    (la-quay-bar ?c - cho)              ; ô sát quầy bar (lấy đồ uống)
    (do-an ?m - mon)                    ; món m là đồ ăn, do bếp làm
    (do-uong ?m - mon)                  ; món m là đồ uống, do quầy bar pha
    (mon-cua ?m - mon ?k - khach)       ; món m do khách k gọi
    (ngan-cua ?n - ngan ?r - robot)     ; ngăn khay thuộc robot nào
    (giam ?l1 ?l2 - muc-pin)            ; l2 = l1 - 1
    (pin-day ?l - muc-pin)              ; mức pin đầy
    ;; --- thay đổi ---
    (o ?r - robot ?c - cho)
    (trong ?c - cho)                    ; ô sàn không có robot nào (mỗi ô tối đa 1 robot)
    (pin ?r - robot ?l - muc-pin)
    (ranh-tay ?r - robot)               ; không dẫn khách; khi đang dẫn chỉ được di và xep-ban
    (khach-cho ?k - khach)              ; khách đang đợi ở cửa
    (dang-dan ?r - robot ?k - khach)    ; robot đang dẫn khách
    (khach-ngoi ?k - khach ?b - ban)
    (ban-trong ?b - ban)
    (ban-sach ?b - ban)
    (co-bat-ban ?b - ban)               ; trên bàn còn bát đĩa bẩn
    (da-don ?b - ban)                   ; đã dọn bát, chưa lau
    (chua-goi ?m - mon)                 ; món khách muốn nhưng chưa order
    (da-goi ?m - mon)                   ; món đã được order, bếp hoặc quầy bar đang làm
    (ngan-trong ?n - ngan)
    (mon-tren ?m - mon ?n - ngan)
    (bat-ban-tren ?n - ngan)
    (da-phuc-vu ?m - mon))

  ;; 1. Di chuyển sang ô kề đang trống, tốn 1 mức pin
  (:action di
    :parameters (?r - robot ?tu ?den - cho ?l1 ?l2 - muc-pin)
    :precondition (and (o ?r ?tu) (noi ?tu ?den) (trong ?den) (pin ?r ?l1) (giam ?l1 ?l2))
    :effect (and (not (o ?r ?tu)) (o ?r ?den) (not (trong ?den)) (trong ?tu)
                 (not (pin ?r ?l1)) (pin ?r ?l2)))

  ;; 2. Đón khách ở cửa (bắt đầu dẫn)
  (:action don-khach
    :parameters (?r - robot ?k - khach ?c - cho)
    :precondition (and (o ?r ?c) (la-cua ?c) (khach-cho ?k) (ranh-tay ?r))
    :effect (and (dang-dan ?r ?k) (not (khach-cho ?k)) (not (ranh-tay ?r))))

  ;; 3. Xếp khách vào bàn trống và sạch
  (:action xep-ban
    :parameters (?r - robot ?k - khach ?b - ban ?c - cho)
    :precondition (and (o ?r ?c) (ban-tai ?b ?c) (dang-dan ?r ?k)
                       (ban-trong ?b) (ban-sach ?b))
    :effect (and (khach-ngoi ?k ?b) (ranh-tay ?r)
                 (not (dang-dan ?r ?k)) (not (ban-trong ?b))))

  ;; 4. Nhận order một món tại bàn khách
  (:action nhan-order
    :parameters (?r - robot ?m - mon ?k - khach ?b - ban ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (ban-tai ?b ?c) (khach-ngoi ?k ?b) (mon-cua ?m ?k)
                       (chua-goi ?m))
    :effect (and (da-goi ?m) (not (chua-goi ?m))))

  ;; 5. Lấy đồ ăn đã order ở bếp lên một ngăn trống
  (:action lay-do-an
    :parameters (?r - robot ?m - mon ?n - ngan ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (la-bep ?c) (do-an ?m) (da-goi ?m)
                       (ngan-cua ?n ?r) (ngan-trong ?n))
    :effect (and (mon-tren ?m ?n) (not (ngan-trong ?n)) (not (da-goi ?m))))

  ;; 6. Lấy đồ uống đã order ở quầy bar lên một ngăn trống
  (:action lay-do-uong
    :parameters (?r - robot ?m - mon ?n - ngan ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (la-quay-bar ?c) (do-uong ?m) (da-goi ?m)
                       (ngan-cua ?n ?r) (ngan-trong ?n))
    :effect (and (mon-tren ?m ?n) (not (ngan-trong ?n)) (not (da-goi ?m))))

  ;; 7. Phục vụ món cho đúng khách tại bàn
  (:action phuc-vu
    :parameters (?r - robot ?m - mon ?n - ngan ?k - khach ?b - ban ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (ban-tai ?b ?c) (khach-ngoi ?k ?b) (mon-cua ?m ?k)
                       (ngan-cua ?n ?r) (mon-tren ?m ?n))
    :effect (and (da-phuc-vu ?m) (ngan-trong ?n) (not (mon-tren ?m ?n))))

  ;; 8. Dọn bát bẩn ở bàn lên một ngăn trống
  (:action don-bat
    :parameters (?r - robot ?b - ban ?n - ngan ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (ban-tai ?b ?c) (co-bat-ban ?b)
                       (ngan-cua ?n ?r) (ngan-trong ?n))
    :effect (and (bat-ban-tren ?n) (da-don ?b)
                 (not (co-bat-ban ?b)) (not (ngan-trong ?n))))

  ;; 9. Trả bát bẩn ở khu rửa, ngăn trống lại
  (:action tra-bat
    :parameters (?r - robot ?n - ngan ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (la-khu-rua ?c) (ngan-cua ?n ?r) (bat-ban-tren ?n))
    :effect (and (ngan-trong ?n) (not (bat-ban-tren ?n))))

  ;; 10. Lau bàn đã dọn -> bàn sạch, đón được khách mới
  (:action lau-ban
    :parameters (?r - robot ?b - ban ?c - cho)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (ban-tai ?b ?c) (da-don ?b))
    :effect (and (ban-sach ?b) (not (da-don ?b))))

  ;; 11. Sạc pin đầy tại trạm sạc
  (:action sac-pin
    :parameters (?r - robot ?c - cho ?l ?f - muc-pin)
    :precondition (and (o ?r ?c) (ranh-tay ?r) (la-tram-sac ?c) (pin ?r ?l) (pin-day ?f))
    :effect (and (not (pin ?r ?l)) (pin ?r ?f)))
)
