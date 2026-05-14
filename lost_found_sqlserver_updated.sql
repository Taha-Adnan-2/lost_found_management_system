-- ============================================================
--   SMART CAMPUS LOST & FOUND MANAGEMENT SYSTEM
--   DBMS    : Microsoft SQL Server (T-SQL)
--   Tool    : SQL Server Management Studio (SSMS)
-- ============================================================

-- ── Create & select database ──────────────────────────────────────────────────
IF EXISTS (SELECT name FROM sys.databases WHERE name = N'lost_found_db')
    DROP DATABASE lost_found_db;
GO

CREATE DATABASE lost_found_db;
GO

USE lost_found_db;
GO


-- ============================================================
-- SECTION 1: DDL — TABLE DEFINITIONS
-- ============================================================

-- 1.1  Category
CREATE TABLE Category (
    category_id   INT           IDENTITY(1,1) PRIMARY KEY,
    name          VARCHAR(60)   NOT NULL,
    description   VARCHAR(255),
    CONSTRAINT uq_category_name UNIQUE (name)
);
GO

-- 1.2  Location
CREATE TABLE Location (
    location_id   INT           IDENTITY(1,1) PRIMARY KEY,
    building      VARCHAR(100)  NOT NULL,
    area_name     VARCHAR(100)  NOT NULL,
    floor         VARCHAR(20),
    room_number   VARCHAR(20)
);
GO

-- 1.3  Student
CREATE TABLE Student (
    student_id       INT          IDENTITY(1,1) PRIMARY KEY,
    name             VARCHAR(100) NOT NULL,
    email            VARCHAR(100) NOT NULL,
    phone            VARCHAR(20),
    department       VARCHAR(100),
    enrollment_year  SMALLINT,
    CONSTRAINT uq_student_email UNIQUE (email)
);
GO

-- 1.4  Staff
CREATE TABLE Staff (
    staff_id    INT          IDENTITY(1,1) PRIMARY KEY,
    name        VARCHAR(100) NOT NULL,
    email       VARCHAR(100) NOT NULL,
    phone       VARCHAR(20),
    role        VARCHAR(50)  NOT NULL,
    department  VARCHAR(100),
    CONSTRAINT uq_staff_email UNIQUE (email)
);
GO

-- 1.5  Item
--      ENUM replaced with VARCHAR + CHECK constraint
CREATE TABLE Item (
    item_id            INT           IDENTITY(1,1) PRIMARY KEY,
    title              VARCHAR(100)  NOT NULL,
    description        NVARCHAR(MAX),
    date_found         DATE          NOT NULL,
    date_reported      DATE          NOT NULL DEFAULT (CAST(GETDATE() AS DATE)),
    status             VARCHAR(20)   NOT NULL DEFAULT 'Unclaimed',
    category_id        INT           NOT NULL,
    location_id        INT           NOT NULL,
    found_by_staff_id  INT,
    CONSTRAINT chk_item_status CHECK (status IN ('Unclaimed','Under Review','Claimed','Disposed')),
    CONSTRAINT fk_item_category FOREIGN KEY (category_id)       REFERENCES Category(category_id),
    CONSTRAINT fk_item_location FOREIGN KEY (location_id)       REFERENCES Location(location_id),
    CONSTRAINT fk_item_staff    FOREIGN KEY (found_by_staff_id) REFERENCES Staff(staff_id)
);
GO

-- 1.6  ClaimRequest
CREATE TABLE ClaimRequest (
    claim_id              INT           IDENTITY(1,1) PRIMARY KEY,
    item_id               INT           NOT NULL,
    student_id            INT           NOT NULL,
    claim_date            DATE          NOT NULL DEFAULT (CAST(GETDATE() AS DATE)),
    status                VARCHAR(20)   NOT NULL DEFAULT 'Pending',
    ownership_description NVARCHAR(MAX),
    resolved_by_staff_id  INT,
    resolved_date         DATE,
    CONSTRAINT chk_claim_status CHECK (status IN ('Pending','Approved','Rejected')),
    CONSTRAINT fk_claim_item    FOREIGN KEY (item_id)              REFERENCES Item(item_id),
    CONSTRAINT fk_claim_student FOREIGN KEY (student_id)           REFERENCES Student(student_id),
    CONSTRAINT fk_claim_staff   FOREIGN KEY (resolved_by_staff_id) REFERENCES Staff(staff_id)
);
GO

-- 1.7  Notification
CREATE TABLE Notification (
    notification_id   INT           IDENTITY(1,1) PRIMARY KEY,
    student_id        INT           NOT NULL,
    item_id           INT           NOT NULL,
    message           VARCHAR(350)  NOT NULL,
    sent_at           DATETIME      NOT NULL DEFAULT GETDATE(),
    is_read           BIT           NOT NULL DEFAULT 0,
    notification_type VARCHAR(20)   NOT NULL DEFAULT 'New Match',
    CONSTRAINT chk_notif_type CHECK (notification_type IN ('New Match','Claim Update','Reminder')),
    CONSTRAINT fk_notif_student FOREIGN KEY (student_id) REFERENCES Student(student_id),
    CONSTRAINT fk_notif_item    FOREIGN KEY (item_id)    REFERENCES Item(item_id)
);
GO


-- ============================================================
-- SECTION 2: DML — SAMPLE DATA
-- ============================================================

-- 2.1  Categories
INSERT INTO Category (name, description) VALUES
('Electronics',    'Phones, laptops, chargers, earbuds, etc.'),
('Stationery',     'Pens, notebooks, calculators, geometry sets'),
('Clothing',       'Jackets, scarves, caps, uniforms'),
('Accessories',    'Watches, wallets, bags, keychains'),
('Books',          'Textbooks, novels, library books'),
('ID / Cards',     'Student cards, CNICs, bank cards'),
('Sports',         'Sports equipment and gym items'),
('Miscellaneous',  'Items that do not fit other categories');
GO

-- 2.2  Locations
INSERT INTO Location (building, area_name, floor, room_number) VALUES
('Main Academic Block',   'Lecture Hall A',       '1st',    'LH-101'),
('Main Academic Block',   'Computer Lab 1',        '2nd',    'CL-201'),
('Main Academic Block',   'Library Reading Room',  'Ground', 'LIB-GF'),
('Engineering Block',     'Mechanical Workshop',   '1st',    'MW-110'),
('Engineering Block',     'Electrical Lab',        '2nd',    'EL-205'),
('Student Center',        'Cafeteria',             'Ground', NULL),
('Student Center',        'Prayer Room',           '1st',    NULL),
('Sports Complex',        'Basketball Court',      'Ground', NULL),
('Sports Complex',        'Gymnasium',             '1st',    NULL),
('Administration Block',  'Reception',             'Ground', 'REC-01'),
('Campus Grounds',        'Main Parking Lot',      NULL,     NULL),
('Campus Grounds',        'Central Garden',        NULL,     NULL);
GO

-- 2.3  Students
INSERT INTO Student (name, email, phone, department, enrollment_year) VALUES
('Ali Hassan',       'ali.hassan@campus.edu.pk',      '0301-1234567', 'Computer Science',  2022),
('Sara Malik',       'sara.malik@campus.edu.pk',      '0312-2345678', 'Electrical Eng.',   2021),
('Usman Tariq',      'usman.tariq@campus.edu.pk',     '0333-3456789', 'Business Admin',    2023),
('Ayesha Khan',      'ayesha.khan@campus.edu.pk',     '0345-4567890', 'Computer Science',  2022),
('Bilal Ahmed',      'bilal.ahmed@campus.edu.pk',     '0321-5678901', 'Mechanical Eng.',   2020),
('Fatima Noor',      'fatima.noor@campus.edu.pk',     '0311-6789012', 'Mathematics',       2023),
('Hassan Raza',      'hassan.raza@campus.edu.pk',     '0302-7890123', 'Civil Engineering', 2021),
('Zainab Siddiqui',  'zainab.siddiqui@campus.edu.pk', '0322-8901234', 'Electrical Eng.',   2022),
('Hamza Sheikh',     'hamza.sheikh@campus.edu.pk',    '0313-9012345', 'Computer Science',  2023),
('Maryam Iqbal',     'maryam.iqbal@campus.edu.pk',   '0303-0123456', 'Business Admin',    2020);
GO

-- 2.4  Staff
INSERT INTO Staff (name, email, phone, role, department) VALUES
('Mr. Imran Butt',      'imran.butt@campus.edu.pk',     '0300-1111111', 'Security',         'Security Office'),
('Ms. Rubina Shah',     'rubina.shah@campus.edu.pk',    '0300-2222222', 'Admin Officer',    'Administration'),
('Mr. Khalid Mehmood',  'khalid.mehmood@campus.edu.pk', '0300-3333333', 'Janitor',          'Facilities'),
('Ms. Amna Farooq',     'amna.farooq@campus.edu.pk',    '0300-4444444', 'Lost&Found Desk',  'Student Affairs'),
('Mr. Tariq Saleem',    'tariq.saleem@campus.edu.pk',   '0300-5555555', 'Security',         'Security Office');
GO

-- 2.5  Items
INSERT INTO Item (title, description, date_found, date_reported, status, category_id, location_id, found_by_staff_id) VALUES
('Samsung Galaxy A54',       'Black phone with cracked back cover, lock screen shows stars wallpaper',         '2025-01-10','2025-01-10','Claimed',       1,  2, 1),
('Apple EarPods',            'White wired EarPods in a white plastic case',                                    '2025-01-15','2025-01-15','Unclaimed',     1,  1, 3),
('Blue HP Calculator',       'HP 991 scientific calculator, name "Sara" scratched on back',                    '2025-01-18','2025-01-18','Claimed',       2,  2, 1),
('Grey Wool Scarf',          'Long grey knitted scarf with a small tear near one end',                         '2025-01-20','2025-01-20','Unclaimed',     3,  7, 3),
('Casio Digital Watch',      'Black Casio G-Shock watch, missing the left side button',                        '2025-02-02','2025-02-02','Claimed',       4,  6, 2),
('University ID Card',       'Student ID for Bilal Ahmed, Department of Mechanical Engineering',               '2025-02-05','2025-02-05','Claimed',       6, 10, 4),
('Red Leather Wallet',       'Red bifold wallet containing 2 ATM cards and 500 PKR cash',                     '2025-02-10','2025-02-10','Claimed',       4,  6, 2),
('Data Structures Textbook', 'Cormen CLRS textbook, pages 300-340 highlighted in yellow',                     '2025-02-14','2025-02-14','Unclaimed',     5,  3, 3),
('Blue Denim Jacket',        'Medium-size denim jacket with a logo patch on the left sleeve',                  '2025-02-20','2025-02-20','Under Review',  3,  8, 5),
('Car Keys (Toyota)',        'Toyota Corolla keys on a ring with a red keychain fob',                          '2025-02-25','2025-02-25','Claimed',       4, 11, 1),
('Lenovo Charger (USB-C)',   '65W USB-C Lenovo laptop charger, black cable with frayed tip',                   '2025-03-01','2025-03-01','Unclaimed',     1,  2, 1),
('Physics Notebook',         'A4 spiral notebook, "PHY-301 Quantum" written on cover, blue ink throughout',   '2025-03-03','2025-03-03','Claimed',       2,  1, 3),
('Sports Water Bottle',      'Green 1-litre Nalgene bottle, stickers of football clubs on it',                 '2025-03-08','2025-03-08','Unclaimed',     7,  8, 5),
('HBL Debit Card',           'HBL card ending 4821, issued to "M. Iqbal"',                                    '2025-03-10','2025-03-10','Claimed',       6, 10, 4),
('Reading Glasses',          'Gold-rimmed prescription reading glasses in a brown hard case',                  '2025-03-15','2025-03-15','Unclaimed',     8,  3, 3),
('Football',                 'Size 5 Adidas football, slightly deflated, red and white pattern',               '2025-03-18','2025-03-18','Unclaimed',     7,  8, 5),
('Black Backpack',           'Large black Jansport backpack with yellow zip pulls, laptop sleeve inside',      '2025-03-22','2025-03-22','Under Review',  4,  5, 1),
('Umbrella',                 'Compact navy blue umbrella with a wooden handle, brand unknown',                 '2025-03-25','2025-03-25','Unclaimed',     8, 12, 3),
('Canon DSLR Battery',       'LP-E6N battery for Canon 5D series, taped label reads "Media Dept"',            '2025-04-01','2025-04-01','Unclaimed',     1,  1, 1),
('Geometry Set',             'Full Staedtler geometry set in a metal tin, name "Hassan" on lid',               '2025-04-04','2025-04-04','Claimed',       2,  1, 3);
GO

-- 2.6  Claim Requests
INSERT INTO ClaimRequest (item_id, student_id, claim_date, status, ownership_description, resolved_by_staff_id, resolved_date) VALUES
(1,  1,  '2025-01-12', 'Approved', 'My phone has a cracked back, stars wallpaper, and my contact saved as Home.',           4, '2025-01-13'),
(3,  2,  '2025-01-20', 'Approved', 'My name Sara is scratched on the back, it has a sticker inside the battery slot.',      4, '2025-01-21'),
(5,  3,  '2025-02-04', 'Approved', 'I lost my G-Shock last week. Missing left button was there before I lost it.',          2, '2025-02-05'),
(6,  5,  '2025-02-06', 'Approved', 'That is my student ID. My face is on it, DOB 12-March-2001.',                           4, '2025-02-07'),
(7,  3,  '2025-02-11', 'Approved', 'Red wallet, 2 cards (Meezan and HBL) and 500 note.',                                    2, '2025-02-12'),
(9,  7,  '2025-02-22', 'Pending',  'I lost a denim jacket at the basketball court. Had a Nike patch on the sleeve.',        NULL, NULL),
(9,  4,  '2025-02-23', 'Rejected', 'My jacket was medium size blue denim but mine had no patches.',                         2, '2025-02-24'),
(10, 5,  '2025-02-27', 'Approved', 'Toyota Corolla 2019, my car registration sticker is on the fob.',                       1, '2025-02-28'),
(12, 6,  '2025-03-05', 'Approved', 'PHY-301 notebook. My handwriting is cursive and I use only blue ink.',                  4, '2025-03-06'),
(14, 10, '2025-03-12', 'Approved', 'HBL debit card ending 4821, my account is under Maryam Iqbal.',                        4, '2025-03-13'),
(17, 8,  '2025-03-24', 'Pending',  'Large black Jansport bag, yellow zips, had a MacBook Air inside when lost.',            NULL, NULL),
(20, 7,  '2025-04-06', 'Approved', 'My geometry set, name Hassan on the lid, compass is slightly bent.',                   4, '2025-04-07'),
(1,  9,  '2025-01-11', 'Rejected', 'I think that might be my phone, I had a cracked screen too.',                           2, '2025-01-12');
GO

-- 2.7  Notifications
INSERT INTO Notification (student_id, item_id, message, sent_at, is_read, notification_type) VALUES
(1,  1,  'A Samsung Galaxy phone matching your report has been found in Computer Lab 1.',                   '2025-01-10 14:00:00', 1, 'New Match'),
(2,  3,  'An HP calculator with the name Sara has been recovered. Please visit the Lost & Found desk.',    '2025-01-18 10:30:00', 1, 'New Match'),
(3,  5,  'Your claim for the Casio G-Shock watch has been approved. Collect from Administration.',         '2025-02-05 09:00:00', 1, 'Claim Update'),
(5,  6,  'Your University ID card has been found at the Reception. Please collect it.',                    '2025-02-05 11:00:00', 1, 'New Match'),
(7,  9,  'Your claim for the Blue Denim Jacket is under review. You will be notified in 48 hours.',        '2025-02-22 16:00:00', 0, 'Claim Update'),
(4,  9,  'Your claim for the Blue Denim Jacket has been rejected. Another claim was approved.',            '2025-02-24 10:00:00', 1, 'Claim Update'),
(8,  17, 'Your claim for the Black Backpack is pending verification. Staff will contact you.',             '2025-03-24 15:00:00', 0, 'Claim Update'),
(6,  12, 'Your Physics notebook claim has been approved! Collect from the Lost & Found desk today.',       '2025-03-06 08:30:00', 1, 'Claim Update'),
(1,  2,  'Reminder: White Apple EarPods found in Lecture Hall A are still unclaimed. Is this yours?',     '2025-02-10 12:00:00', 0, 'Reminder'),
(10, 14, 'Your HBL Debit Card has been recovered. Please bring your CNIC to collect it.',                 '2025-03-10 09:45:00', 1, 'New Match');
GO


-- ============================================================
-- SECTION 3: VIEWS
-- (Each CREATE VIEW must be first in its batch — separated by GO)
-- ============================================================

-- 3.1  Unclaimed items with full details
GO
CREATE VIEW v_unclaimed_items AS
SELECT
    i.item_id,
    i.title,
    i.description,
    i.date_found,
    DATEDIFF(DAY, i.date_found, GETDATE())             AS days_unclaimed,
    c.name                                             AS category,
    CONCAT(l.building, ' — ', l.area_name)             AS location,
    s.name                                             AS found_by
FROM Item i
JOIN Category  c ON i.category_id       = c.category_id
JOIN Location  l ON i.location_id       = l.location_id
LEFT JOIN Staff s ON i.found_by_staff_id = s.staff_id
WHERE i.status = 'Unclaimed';
GO

-- 3.2  Resolved (approved) claims
CREATE VIEW v_resolved_claims AS
SELECT
    cr.claim_id,
    i.title                                              AS item_title,
    st.name                                              AS claimed_by,
    st.department,
    cr.claim_date,
    cr.resolved_date,
    DATEDIFF(DAY, cr.claim_date, cr.resolved_date)       AS days_to_resolve,
    sf.name                                              AS resolved_by_staff
FROM ClaimRequest cr
JOIN Item    i  ON cr.item_id              = i.item_id
JOIN Student st ON cr.student_id           = st.student_id
JOIN Staff   sf ON cr.resolved_by_staff_id = sf.staff_id
WHERE cr.status = 'Approved';
GO

-- 3.3  Item summary (dashboard/reporting)
CREATE VIEW v_item_summary AS
SELECT
    i.item_id,
    i.title,
    i.status,
    c.name                                          AS category,
    CONCAT(l.building, ', ', l.area_name)           AS location,
    l.floor,
    i.date_found,
    COUNT(cr.claim_id)                              AS total_claims
FROM Item i
JOIN Category     c  ON i.category_id  = c.category_id
JOIN Location     l  ON i.location_id  = l.location_id
LEFT JOIN ClaimRequest cr ON i.item_id = cr.item_id
GROUP BY i.item_id, i.title, i.status, c.name, l.building, l.area_name, l.floor, i.date_found;
GO


-- ============================================================
-- SECTION 4: ANALYTICAL QUERIES
-- ============================================================

-- Q1: Top 5 locations by number of items found
SELECT TOP 5
    CONCAT(l.building, ' — ', l.area_name) AS location,
    COUNT(i.item_id)                        AS items_found
FROM Item i
JOIN Location l ON i.location_id = l.location_id
GROUP BY l.location_id, l.building, l.area_name
ORDER BY items_found DESC;

-- Q2: Most common lost item categories
SELECT
    c.name                                                             AS category,
    COUNT(i.item_id)                                                   AS total_items,
    ROUND(COUNT(i.item_id) * 100.0 / (SELECT COUNT(*) FROM Item), 1)  AS percentage
FROM Item i
JOIN Category c ON i.category_id = c.category_id
GROUP BY c.category_id, c.name
ORDER BY total_items DESC;

-- Q3: Monthly trend of items reported
-- DATE_FORMAT('%Y-%m') → FORMAT(date,'yyyy-MM')  in T-SQL
SELECT
    FORMAT(date_reported, 'yyyy-MM')                                         AS month,
    COUNT(*)                                                                  AS items_reported,
    SUM(CASE WHEN status = 'Claimed'   THEN 1 ELSE 0 END)                    AS claimed,
    SUM(CASE WHEN status = 'Unclaimed' THEN 1 ELSE 0 END)                    AS unclaimed
FROM Item
GROUP BY FORMAT(date_reported, 'yyyy-MM')
ORDER BY month;

-- Q4: Claim success rate by department
SELECT
    st.department,
    COUNT(cr.claim_id)                                                AS total_claims,
    SUM(CASE WHEN cr.status = 'Approved' THEN 1 ELSE 0 END)          AS approved,
    SUM(CASE WHEN cr.status = 'Rejected' THEN 1 ELSE 0 END)          AS rejected,
    ROUND(
        SUM(CASE WHEN cr.status = 'Approved' THEN 1 ELSE 0 END)
        * 100.0 / COUNT(cr.claim_id), 1)                              AS success_rate_pct
FROM ClaimRequest cr
JOIN Student st ON cr.student_id = st.student_id
GROUP BY st.department
ORDER BY success_rate_pct DESC;

-- Q5: Keyword search on item description (LIKE — same syntax as MySQL)
SELECT
    item_id,
    title,
    description,
    status,
    date_found
FROM Item
WHERE description LIKE '%wallet%'
   OR description LIKE '%black%'
   OR title       LIKE '%wallet%';

-- Q6: Students with multiple claim requests
SELECT
    st.name                                                           AS student,
    st.department,
    COUNT(cr.claim_id)                                                AS total_claims,
    SUM(CASE WHEN cr.status = 'Approved' THEN 1 ELSE 0 END)          AS approved_claims
FROM ClaimRequest cr
JOIN Student st ON cr.student_id = st.student_id
GROUP BY st.student_id, st.name, st.department
HAVING COUNT(cr.claim_id) > 1
ORDER BY total_claims DESC;

-- Q7: Items unclaimed for more than 30 days
-- DATEDIFF(CURDATE(), date_found) → DATEDIFF(DAY, date_found, GETDATE())
SELECT
    item_id,
    title,
    date_found,
    DATEDIFF(DAY, date_found, GETDATE()) AS days_unclaimed
FROM Item
WHERE status = 'Unclaimed'
  AND DATEDIFF(DAY, date_found, GETDATE()) > 30
ORDER BY days_unclaimed DESC;

-- Q8: Staff performance — claims resolved
SELECT
    sf.name                                                               AS staff_member,
    sf.role,
    COUNT(cr.claim_id)                                                    AS claims_resolved,
    MIN(DATEDIFF(DAY, cr.claim_date, cr.resolved_date))                   AS fastest_resolution_days,
    AVG(CAST(DATEDIFF(DAY, cr.claim_date, cr.resolved_date) AS FLOAT))   AS avg_resolution_days
FROM ClaimRequest cr
JOIN Staff sf ON cr.resolved_by_staff_id = sf.staff_id
WHERE cr.status = 'Approved'
GROUP BY sf.staff_id, sf.name, sf.role
ORDER BY claims_resolved DESC;

-- Q9: Unread notifications per student
SELECT
    st.name                      AS student,
    st.email,
    COUNT(n.notification_id)     AS unread_notifications
FROM Notification n
JOIN Student st ON n.student_id = st.student_id
WHERE n.is_read = 0
GROUP BY st.student_id, st.name, st.email
ORDER BY unread_notifications DESC;

-- Q10: Items with multiple competing claim requests
SELECT
    i.item_id,
    i.title,
    i.status,
    COUNT(cr.claim_id)                                                    AS total_claims,
    SUM(CASE WHEN cr.status = 'Pending'  THEN 1 ELSE 0 END)              AS pending_claims,
    SUM(CASE WHEN cr.status = 'Approved' THEN 1 ELSE 0 END)              AS approved_claims
FROM ClaimRequest cr
JOIN Item i ON cr.item_id = i.item_id
GROUP BY i.item_id, i.title, i.status
HAVING COUNT(cr.claim_id) > 1
ORDER BY total_claims DESC;

-- Q11: Students who have never filed a claim (subquery with NOT IN)
SELECT
    student_id,
    name,
    email,
    department
FROM Student
WHERE student_id NOT IN (
    SELECT DISTINCT student_id FROM ClaimRequest
);

-- Q12: Correlated subquery — items found in buildings with more than 2 found items
SELECT
    i.item_id,
    i.title,
    l.building
FROM Item i
JOIN Location l ON i.location_id = l.location_id
WHERE (
    SELECT COUNT(*)
    FROM Item i2
    JOIN Location l2 ON i2.location_id = l2.location_id
    WHERE l2.building = l.building
) > 2
ORDER BY l.building, i.date_found;

-- Q13: View query — unclaimed items sorted by days unclaimed
SELECT * FROM v_unclaimed_items
ORDER BY days_unclaimed DESC;

-- Q14: View query — resolved claims with turnaround time
SELECT * FROM v_resolved_claims
ORDER BY days_to_resolve;

-- Q15: Status distribution via summary view
SELECT
    status,
    COUNT(*) AS count
FROM v_item_summary
GROUP BY status;


-- ============================================================
-- SECTION 5: AGGREGATE & GROUP BY / HAVING
-- ============================================================

-- A1: Average days to resolve by staff role
SELECT
    sf.role,
    COUNT(cr.claim_id)                                                         AS total_resolved,
    ROUND(AVG(CAST(DATEDIFF(DAY, cr.claim_date, cr.resolved_date) AS FLOAT)),1) AS avg_days
FROM ClaimRequest cr
JOIN Staff sf ON cr.resolved_by_staff_id = sf.staff_id
WHERE cr.status = 'Approved'
GROUP BY sf.role
HAVING COUNT(cr.claim_id) >= 1
ORDER BY avg_days;

-- A2: Departments with claim approval rate above 50%
SELECT
    st.department,
    COUNT(*) AS total_claims,
    ROUND(SUM(CASE WHEN cr.status='Approved' THEN 1.0 ELSE 0 END) * 100.0 / COUNT(*), 1) AS approval_rate
FROM ClaimRequest cr
JOIN Student st ON cr.student_id = st.student_id
GROUP BY st.department
HAVING ROUND(SUM(CASE WHEN cr.status='Approved' THEN 1.0 ELSE 0 END) * 100.0 / COUNT(*), 1) > 50
ORDER BY approval_rate DESC;

-- A3: Unclaimed items count by category
SELECT
    c.name           AS category,
    COUNT(i.item_id) AS unclaimed_count
FROM Item i
JOIN Category c ON i.category_id = c.category_id
WHERE i.status = 'Unclaimed'
GROUP BY c.category_id, c.name
ORDER BY unclaimed_count DESC;


-- ============================================================
-- SECTION 6: INDEXES (Performance Optimization)
-- ============================================================
-- Indexes speed up SELECT queries by letting SQL Server locate
-- rows without scanning the entire table.

-- 6.1  Index on Item.status — most-queried filter column
--      Speeds up dashboard KPI counts and status-based searches
CREATE INDEX idx_item_status
    ON Item (status);
GO

-- 6.2  Index on Item.category_id — used in every category join/filter
CREATE INDEX idx_item_category
    ON Item (category_id);
GO

-- 6.3  Index on Item.location_id — used in location-based analytics
CREATE INDEX idx_item_location
    ON Item (location_id);
GO

-- 6.4  Composite index on Item (status, date_found)
--      Optimises "unclaimed items older than N days" query (Q7 / Analytics page)
CREATE INDEX idx_item_status_date
    ON Item (status, date_found);
GO

-- 6.5  Index on ClaimRequest.item_id — speeds up claim lookups per item
CREATE INDEX idx_claim_item
    ON ClaimRequest (item_id);
GO

-- 6.6  Index on ClaimRequest.student_id — speeds up per-student claim history
CREATE INDEX idx_claim_student
    ON ClaimRequest (student_id);
GO

-- 6.7  Index on ClaimRequest.status — used in pending/approved/rejected filters
CREATE INDEX idx_claim_status
    ON ClaimRequest (status);
GO

-- 6.8  Index on Notification.student_id + is_read — unread notification counts
CREATE INDEX idx_notif_student_read
    ON Notification (student_id, is_read);
GO

-- 6.9  Index on Student.email — unique lookup, also used in search
--      (The UNIQUE constraint already creates an index, this is illustrative)
-- CREATE INDEX idx_student_email ON Student (email);  -- already covered by UQ constraint

-- 6.10 Index on Item.date_reported — used in monthly trend analytics (GROUP BY month)
CREATE INDEX idx_item_date_reported
    ON Item (date_reported);
GO


-- ============================================================
-- SECTION 7: SCHEMA EVOLUTION (ALTER TABLE)
-- ============================================================
-- ALTER TABLE is used to modify an existing table structure
-- without dropping and recreating it.

-- 7.1  Add a 'priority_flag' column to Item to mark high-priority items
--      (e.g. ID cards, laptops) for faster processing
ALTER TABLE Item
    ADD priority_flag BIT NOT NULL DEFAULT 0;
GO

-- 7.2  Add a 'contact_attempts' counter to ClaimRequest
--      to track how many times staff tried to contact the student
ALTER TABLE ClaimRequest
    ADD contact_attempts TINYINT NOT NULL DEFAULT 0;
GO

-- 7.3  Add a CHECK constraint to enforce valid contact_attempts range
ALTER TABLE ClaimRequest
    ADD CONSTRAINT chk_contact_attempts CHECK (contact_attempts BETWEEN 0 AND 10);
GO

-- 7.4  Add a 'resolved_notes' column to ClaimRequest for staff remarks
ALTER TABLE ClaimRequest
    ADD resolved_notes NVARCHAR(500) NULL;
GO

-- 7.5  Widen the Notification.message column from VARCHAR(350) to VARCHAR(500)
ALTER TABLE Notification
    ALTER COLUMN message VARCHAR(500) NOT NULL;
GO

-- 7.6  Add a default constraint name to Item.date_reported (named constraint)
ALTER TABLE Item
    ADD CONSTRAINT df_item_date_reported DEFAULT (CAST(GETDATE() AS DATE)) FOR date_reported;
GO


-- ============================================================
-- SECTION 8: EXTENDED QUERIES
-- ============================================================
-- These queries fulfil remaining rubric requirements:
-- BETWEEN, FROM-clause subqueries, DISTINCT, and DELETE.

-- ── BETWEEN: Range Searches ───────────────────────────────────

-- B1: Items found within a specific date range (BETWEEN on DATE)
SELECT
    item_id,
    title,
    status,
    date_found
FROM Item
WHERE date_found BETWEEN '2025-02-01' AND '2025-03-31'
ORDER BY date_found;

-- B2: Students enrolled between two years (BETWEEN on SMALLINT)
SELECT
    student_id,
    name,
    department,
    enrollment_year
FROM Student
WHERE enrollment_year BETWEEN 2021 AND 2023
ORDER BY enrollment_year, name;

-- B3: Claims resolved within a turnaround window (BETWEEN on computed value)
SELECT
    cr.claim_id,
    i.title,
    cr.claim_date,
    cr.resolved_date,
    DATEDIFF(DAY, cr.claim_date, cr.resolved_date) AS days_to_resolve
FROM ClaimRequest cr
JOIN Item i ON cr.item_id = i.item_id
WHERE cr.status = 'Approved'
  AND DATEDIFF(DAY, cr.claim_date, cr.resolved_date) BETWEEN 1 AND 3
ORDER BY days_to_resolve;


-- ── FROM-Clause Subqueries (Derived Tables) ───────────────────

-- F1: Category-level summary — avg days unclaimed per category
--     The inner query (derived table) pre-computes days per item,
--     the outer query aggregates by category.
SELECT
    sub.category,
    COUNT(sub.item_id)                              AS unclaimed_items,
    ROUND(AVG(CAST(sub.days_unclaimed AS FLOAT)),1) AS avg_days_unclaimed,
    MAX(sub.days_unclaimed)                         AS max_days_unclaimed
FROM (
    SELECT
        i.item_id,
        c.name                                          AS category,
        DATEDIFF(DAY, i.date_found, GETDATE())          AS days_unclaimed
    FROM Item i
    JOIN Category c ON i.category_id = c.category_id
    WHERE i.status = 'Unclaimed'
) AS sub
GROUP BY sub.category
ORDER BY avg_days_unclaimed DESC;

-- F2: Students ranked by total claims using a derived table
SELECT
    sub.student_name,
    sub.department,
    sub.total_claims,
    sub.approved_claims,
    ROUND(sub.approved_claims * 100.0 / NULLIF(sub.total_claims, 0), 1) AS success_rate_pct
FROM (
    SELECT
        st.name                                                     AS student_name,
        st.department,
        COUNT(cr.claim_id)                                          AS total_claims,
        SUM(CASE WHEN cr.status = 'Approved' THEN 1 ELSE 0 END)    AS approved_claims
    FROM ClaimRequest cr
    JOIN Student st ON cr.student_id = st.student_id
    GROUP BY st.student_id, st.name, st.department
) AS sub
ORDER BY sub.total_claims DESC;

-- F3: Locations with above-average item counts (derived table in FROM + WHERE)
SELECT
    loc_summary.location,
    loc_summary.item_count
FROM (
    SELECT
        CONCAT(l.building, ' — ', l.area_name) AS location,
        COUNT(i.item_id)                        AS item_count
    FROM Item i
    JOIN Location l ON i.location_id = l.location_id
    GROUP BY l.location_id, l.building, l.area_name
) AS loc_summary
WHERE loc_summary.item_count > (
    SELECT AVG(CAST(cnt AS FLOAT))
    FROM (
        SELECT COUNT(i2.item_id) AS cnt
        FROM Item i2
        GROUP BY i2.location_id
    ) AS avg_sub
)
ORDER BY loc_summary.item_count DESC;


-- ── DISTINCT: Clean Reporting ─────────────────────────────────

-- D1: Distinct buildings that have had at least one item found
SELECT DISTINCT l.building
FROM Item i
JOIN Location l ON i.location_id = l.location_id
ORDER BY l.building;

-- D2: Distinct departments that have active (Pending) claims
SELECT DISTINCT st.department
FROM ClaimRequest cr
JOIN Student st ON cr.student_id = st.student_id
WHERE cr.status = 'Pending'
ORDER BY st.department;

-- D3: Distinct categories of currently unclaimed items
SELECT DISTINCT c.name AS category
FROM Item i
JOIN Category c ON i.category_id = c.category_id
WHERE i.status = 'Unclaimed'
ORDER BY c.name;


-- ── DELETE with WHERE (Safe CRUD) ────────────────────────────

-- DEL1: Delete a specific notification by ID (safe — scoped to one row)
-- DELETE FROM Notification WHERE notification_id = 1;

-- DEL2: Delete all read notifications older than 90 days
-- (Safe: double WHERE scope — is_read AND date threshold)
-- DELETE FROM Notification
-- WHERE is_read = 1
--   AND sent_at < DATEADD(DAY, -90, GETDATE());

-- DEL3: Delete rejected claim requests older than 6 months
-- DELETE FROM ClaimRequest
-- WHERE status = 'Rejected'
--   AND resolved_date < DATEADD(MONTH, -6, GETDATE());

-- DEL4: Delete a specific item (only if it has no claim requests)
-- DELETE FROM Item
-- WHERE item_id = 99
--   AND item_id NOT IN (SELECT item_id FROM ClaimRequest);

-- NOTE: DELETE statements above are commented out to protect sample data.
-- They are production-ready and fully scoped with WHERE clauses.


-- ============================================================
-- END OF SCRIPT
-- ============================================================
