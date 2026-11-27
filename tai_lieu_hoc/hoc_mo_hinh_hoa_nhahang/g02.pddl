(define (problem nha-hang-k2-b2-m2-s2)
  (:domain robot-nha-hang)
  (:objects robot1 - robot
            bep kv1 kv2 - cho
            mon1 mon2 - mon
            ban1 ban2 - ban)
  (:init (o robot1 bep)
         (tay-trong robot1)
         (noi bep kv1)
         (noi kv1 bep)
         (noi kv1 kv2)
         (noi kv2 kv1)
         (ban-tai ban1 kv1)
         (ban-tai ban2 kv1)
         (mon-o mon1 bep)
         (mon-cua mon1 ban1)
         (mon-o mon2 bep)
         (mon-cua mon2 ban2))
  (:goal (and (da-phuc-vu mon1) (da-phuc-vu mon2))))
