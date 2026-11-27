(define (domain robot-nha-hang)
  (:requirements :strips :typing)
  (:types robot cho mon ban)
  (:predicates (o ?r - robot ?c - cho) (noi ?c1 ?c2 - cho)
               (mon-o ?m - mon ?c - cho) (dang-bung ?r - robot ?m - mon)
               (tay-trong ?r - robot) (ban-tai ?b - ban ?c - cho)
               (mon-cua ?m - mon ?b - ban) (da-phuc-vu ?m - mon))
  (:action di
    :parameters (?r - robot ?tu ?den - cho)
    :precondition (and (o ?r ?tu) (noi ?tu ?den))
    :effect (and (not (o ?r ?tu)) (o ?r ?den)))
  (:action lay-mon
    :parameters (?r - robot ?m - mon ?c - cho)
    :precondition (and (o ?r ?c) (mon-o ?m ?c) (tay-trong ?r))
    :effect (and (dang-bung ?r ?m) (not (mon-o ?m ?c)) (not (tay-trong ?r))))
  (:action phuc-vu
    :parameters (?r - robot ?m - mon ?b - ban ?c - cho)
    :precondition (and (o ?r ?c) (ban-tai ?b ?c) (dang-bung ?r ?m) (mon-cua ?m ?b))
    :effect (and (da-phuc-vu ?m) (tay-trong ?r) (not (dang-bung ?r ?m)))))
