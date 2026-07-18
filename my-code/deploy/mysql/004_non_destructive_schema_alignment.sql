-- Non-destructive schema alignment for existing databases created before the
-- current deploy/mysql/init.sql schema. This script only adds missing columns.

DELIMITER //

DROP PROCEDURE IF EXISTS add_column_if_missing//
CREATE PROCEDURE add_column_if_missing(
    IN table_name_in VARCHAR(64),
    IN column_name_in VARCHAR(64),
    IN ddl_in TEXT
)
BEGIN
    IF NOT EXISTS (
        SELECT 1
        FROM information_schema.COLUMNS
        WHERE TABLE_SCHEMA = DATABASE()
          AND TABLE_NAME = table_name_in
          AND COLUMN_NAME = column_name_in
    ) THEN
        SET @ddl = ddl_in;
        PREPARE stmt FROM @ddl;
        EXECUTE stmt;
        DEALLOCATE PREPARE stmt;
    END IF;
END//

DELIMITER ;

CALL add_column_if_missing(
    'user',
    'updated_at',
    'ALTER TABLE `user` ADD COLUMN `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'
);

CALL add_column_if_missing(
    'patrol_car',
    'source',
    'ALTER TABLE `patrol_car` ADD COLUMN `source` VARCHAR(32) NOT NULL DEFAULT ''seeded_dom_patrol'' COMMENT ''位置来源：seeded_dom_patrol / backend_update / simulation'''
);

CALL add_column_if_missing(
    'patrol_car',
    'created_at',
    'ALTER TABLE `patrol_car` ADD COLUMN `created_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP'
);

CALL add_column_if_missing(
    'employee',
    'updated_at',
    'ALTER TABLE `employee` ADD COLUMN `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT ''更新时间'''
);

CALL add_column_if_missing(
    'environment_reading',
    'updated_at',
    'ALTER TABLE `environment_reading` ADD COLUMN `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT ''更新时间'''
);

CALL add_column_if_missing(
    'inspect_record',
    'source',
    'ALTER TABLE `inspect_record` ADD COLUMN `source` VARCHAR(32) NOT NULL DEFAULT ''yolo_proxy'' COMMENT ''记录来源：yolo_proxy / manual_import'''
);

CALL add_column_if_missing(
    'inspect_record',
    'updated_at',
    'ALTER TABLE `inspect_record` ADD COLUMN `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP COMMENT ''更新时间'''
);

CALL add_column_if_missing(
    'sensor_layout_detail',
    'updated_at',
    'ALTER TABLE `sensor_layout_detail` ADD COLUMN `updated_at` TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP'
);

DROP PROCEDURE IF EXISTS add_column_if_missing;
