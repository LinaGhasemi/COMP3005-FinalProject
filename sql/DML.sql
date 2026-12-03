-- 1. Member
INSERT INTO Member
(member_id, first_name, last_name, email, date_of_birth, gender, phone, address)
VALUES
(1, 'Ellen', 'Pompeo', 'ellen.pompeo@example.com', '1969-11-10', 'Female', '613-111-0101', '111 General Street, Ottawa'),
(2, 'Sandra', 'Oh', 'sandra.oh@example.com', '1971-07-20', 'Female', '613-222-0102', '222 Cardio Street, Ottawa'),
(3, 'Chandra', 'Wilson', 'chandra.wilson@example.com', '1969-08-27', 'Female', '613-333-0103', '333 Chief Street, Ottawa'),
(4, 'Patrick', 'Dempsey', 'patrick.dempsey@example.com', '1966-01-13', 'Male', '613-444-0104', '444 Neuro Street, Ottawa'),
(5, 'Justin', 'Chambers', 'justin.chambers@example.com', '1970-07-11', 'Male', '613-555-0105', '555 Child Street, Ottawa');


-- 2. Trainer
INSERT INTO Trainer
(trainer_id, first_name, last_name, email, specialization)
VALUES
(1, 'Eric', 'Dane', 'eric.dane@example.com', 'Strength Training'),
(2, 'Katherine', 'Heigl', 'katherine.heigl@example.com', 'Yoga'),
(3, 'Jesse', 'Williams', 'jesse.williams@example.com', 'Cardio'),
(4, 'Jessica', 'Capshaw', 'jessica.capshaw@example.com', 'Pilates'),
(5, 'Chyler', 'Leigh', 'chyler.leigh@example.com', 'Personal Training');


-- 3. Room
INSERT INTO Room
(room_id, room_name, capacity, room_type)
VALUES
(1, 'Studio A', 25, 'Group Fitness'),
(2, 'Studio B', 20, 'Yoga'),
(3, 'Cardio Studio', 30, 'Cardio'),
(4, 'Training Room 1', 10, 'Personal Training'),
(5, 'Training Room 2', 15, 'Multipurpose');


-- 4. FitnessGoal
INSERT INTO FitnessGoal
(goal_id, member_id, goal_type, target_value, start_date, target_date, status)
VALUES
(1, 1, 'Running Distance (km)', 10.00, '2026-09-01', '2027-01-01', 'Active'),
(2, 2, 'Running Distance (km)', 5.00, '2026-06-01', '2026-10-01', 'Completed'),
(3, 3, 'Weekly Workouts', 4.00, '2026-09-15', '2027-02-15', 'Active'),
(4, 4, 'Weekly Workouts', 3.00, '2026-10-01', '2027-03-01', 'Active'),
(5, 5, 'Weekly Workouts', 5.00, '2026-10-15', '2027-02-01', 'Active');


-- 5. HealthMetric
INSERT INTO HealthMetric
(metric_id, member_id, height, weight, heart_rate, recorded_at)
VALUES
(1, 1, 175.00, 100.50, 72, '2026-10-01 09:00:00'),
(2, 2, 165.00, 102.00, 68, '2026-10-05 10:30:00'),
(3, 3, 150.00, 120.00, 75, '2026-10-10 08:15:00'),
(4, 4, 175.00, 121.50, 70, '2026-10-12 11:00:00'),
(5, 5, 170.00, 124.00, 69, '2026-11-10 09:00:00');


-- 6. FitnessClass
INSERT INTO FitnessClass
(class_id, class_name, trainer_id, room_id, start_time, end_time, capacity, status)
VALUES
(1, 'Morning Yoga', 2, 2, '2026-11-10 09:00:00', '2026-11-10 10:00:00', 15, 'Completed'),
(2, 'Cardio Blast', 3, 3, '2026-11-12 10:00:00', '2026-11-12 11:00:00', 25, 'Completed'),
(3, 'Strength Basics', 1, 1, '2026-11-20 14:00:00', '2026-11-20 15:00:00', 20, 'Scheduled'),
(4, 'Pilates Flow', 4, 1, '2026-11-21 11:00:00', '2026-11-21 12:00:00', 20, 'Scheduled'),
(5, 'Full Body Workout', 5, 5, '2026-11-22 13:00:00', '2026-11-22 14:00:00', 12, 'Scheduled');


-- 7. ClassRegistration
INSERT INTO ClassRegistration
(registration_id, member_id, class_id, registration_date, attendance_status)
VALUES
(1, 1, 1, '2026-11-01 10:00:00', 'Attended'),
(2, 2, 1, '2026-11-02 11:00:00', 'Attended'),
(3, 3, 2, '2026-11-03 09:30:00', 'Attended'),
(4, 4, 3, '2026-11-10 14:00:00', 'Registered'),
(5, 5, 4, '2026-11-11 15:00:00', 'Registered');


-- 8. PersonalTrainingSession
INSERT INTO PersonalTrainingSession
(session_id, member_id, trainer_id, room_id, start_time, end_time, status)
VALUES
(1, 1, 1, 3, '2026-12-08 09:00:00', '2026-12-08 10:00:00', 'Scheduled'),
(2, 2, 2, 2, '2026-12-09 11:00:00', '2026-12-09 12:00:00', 'Scheduled'),
(3, 3, 3, 4, '2026-12-10 15:00:00', '2026-12-10 16:00:00', 'Scheduled'),
(4, 4, 4, 3, '2026-12-11 10:00:00', '2026-12-11 11:00:00', 'Scheduled'),
(5, 5, 5, 5, '2026-12-12 14:00:00', '2026-12-12 15:00:00', 'Scheduled');


-- 9. Equipment
INSERT INTO Equipment
(equipment_id, equipment_name, room_id, equipment_status)
VALUES
(1, 'Treadmill', 4, 'Under Repair'),
(2, 'Exercise Bike', 4, 'Needs Maintenance'),
(3, 'Weight Bench', 3, 'Operational'),
(4, 'Rowing Machine', 5, 'Operational'),
(5, 'Elliptical Machine', 4, 'Out of Service');


-- 10. MaintenanceRecord
INSERT INTO MaintenanceRecord
(maintenance_id, equipment_id, issue_description, reported_date, repair_status, assigned_to_name, resolved_date)
VALUES
(1, 1, 'Treadmill belt is slipping', '2026-11-01', 'In Progress', 'Kim Raver', NULL),
(2, 2, 'Display screen is not working', '2026-11-05', 'Reported', 'Sara Ramirez', NULL),
(3, 3, 'Loose adjustment mechanism', '2026-10-10', 'Resolved', 'Kim Raver', '2026-10-12'),
(4, 4, 'Resistance adjustment issue', '2026-10-15', 'Resolved', 'Sara Ramirez', '2026-10-18'),
(5, 5, 'Machine makes unusual noise', '2026-11-08', 'In Progress', 'Kim Raver', NULL);
