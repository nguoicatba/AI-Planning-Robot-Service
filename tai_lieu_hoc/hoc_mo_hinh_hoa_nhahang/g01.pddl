(define (problem nha-hang-k1-b1-m1-s1)
  (:domain robot-nha-hang)
  (:objects robot1 - robot
            bep kv1 - cho
            mon1 - mon
            ban1 - ban)
  (:init (o robot1 bep)
         (tay-trong robot1)
         (noi bep kv1)
         (noi kv1 bep)
         (ban-tai ban1 kv1)
         (mon-o mon1 bep)
         (mon-cua mon1 ban1))
  (:goal (and (da-phuc-vu mon1))))
