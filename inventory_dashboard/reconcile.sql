-- One row per part + revision + location. Missing counts are not zero.
WITH joined AS (
    SELECT coalesce(e.part_number,c.part_number) AS part_number,
           coalesce(e.revision,c.revision) AS revision,
           coalesce(e.location,c.location) AS location,
           e.qty_on_hand AS erp_qty, c.counted_qty, e.min_qty,
           c.counted_qty - e.qty_on_hand AS variance
    FROM erp e FULL OUTER JOIN counts c USING(part_number,revision,location)
), flags AS (
    SELECT *, CASE WHEN min_qty IS NULL OR counted_qty IS NULL THEN NULL
                   ELSE counted_qty < min_qty END AS below_minimum
    FROM joined
)
SELECT *,
    CASE WHEN erp_qty IS NULL THEN 'Unlisted stock'
         WHEN counted_qty IS NULL THEN 'Count missing'
         WHEN variance < 0 THEN 'Shortage'
         WHEN variance > 0 THEN 'Overage'
         WHEN below_minimum THEN 'Low stock'
         ELSE 'Matched' END AS status
FROM flags
ORDER BY CASE WHEN erp_qty IS NULL THEN 1 WHEN counted_qty IS NULL THEN 2
              WHEN variance < 0 THEN 3 WHEN variance > 0 THEN 4
              WHEN below_minimum THEN 5 ELSE 6 END,
         abs(variance) DESC NULLS LAST, part_number, revision, location
