CREATE TABLE projects (
    project_id INTEGER PRIMARY KEY,
    project_name TEXT,
    department TEXT,
    owner TEXT,
    budget_usd INTEGER,
    status TEXT,
    start_date DATE,
    expected_completion DATE,
    priority TEXT
);

INSERT INTO projects VALUES
(1,'Enterprise AI Assistant','IT','Charlie Brown',250000,'In Progress','2025-01-01','2025-09-30','High'),

(2,'HR Digital Portal','HR','Alice Johnson',80000,'Completed','2024-01-15','2024-12-15','Medium'),

(3,'Finance Analytics Dashboard','Finance','Bob Smith',120000,'In Progress','2025-02-01','2025-08-01','High'),

(4,'Cyber Security Upgrade','Security','Noah Green',180000,'In Progress','2025-01-10','2025-07-15','Critical'),

(5,'Compliance Automation','Compliance','Uma Reed',95000,'Completed','2024-03-01','2024-11-01','Medium'),

(6,'Cloud Migration','IT','Mia King',300000,'In Progress','2025-01-20','2025-12-20','Critical'),

(7,'Payroll Optimization','Finance','Victor Cox',70000,'Completed','2024-04-10','2024-10-10','Low'),

(8,'Employee Training Platform','HR','Sophia Evans',65000,'In Progress','2025-02-15','2025-09-15','Medium'),

(9,'Threat Detection System','Security','Tom Parker',220000,'In Progress','2025-01-05','2025-10-30','Critical'),

(10,'Audit Management System','Compliance','Henry Clark',110000,'Completed','2024-05-01','2024-12-01','Medium'),

(11,'Vendor Management Portal','Operations','Jack Adams',85000,'In Progress','2025-03-01','2025-11-01','Medium'),

(12,'Infrastructure Monitoring','IT','Diana Foster',160000,'In Progress','2025-02-01','2025-08-30','High'),

(13,'Revenue Forecasting Model','Finance','Luke Young',90000,'In Progress','2025-03-15','2025-07-30','High'),

(14,'Employee Wellness Program','HR','Emma Wilson',40000,'Completed','2024-06-01','2024-12-01','Low'),

(15,'Identity Access Management','Security','Aaron Cook',210000,'In Progress','2025-01-25','2025-11-15','Critical'),

(16,'GDPR Compliance Initiative','Compliance','Olivia Baker',140000,'In Progress','2025-02-10','2025-09-10','High'),

(17,'Inventory Automation','Operations','Wendy Diaz',95000,'Completed','2024-02-01','2024-09-01','Medium'),

(18,'Data Warehouse Modernization','IT','Ryan Carter',280000,'In Progress','2025-01-15','2025-12-01','Critical'),

(19,'Fraud Detection Engine','Finance','Queen Turner',175000,'In Progress','2025-02-20','2025-10-20','High'),

(20,'Remote Work Platform','HR','Karen White',60000,'Completed','2024-03-15','2024-11-15','Medium'),

(21,'SIEM Enhancement','Security','Ivy Scott',195000,'In Progress','2025-01-30','2025-10-01','Critical'),

(22,'Regulatory Reporting Tool','Compliance','Bella Morris',105000,'In Progress','2025-02-15','2025-08-15','High'),

(23,'Logistics Tracking System','Operations','Paul Harris',130000,'In Progress','2025-03-01','2025-12-01','Medium'),

(24,'API Gateway Upgrade','IT','Grace Hall',170000,'In Progress','2025-01-10','2025-08-10','High'),

(25,'Budget Planning System','Finance','Zane Bell',85000,'Completed','2024-07-01','2024-12-01','Medium'),

(26,'Recruitment Automation','HR','Yara Ward',55000,'In Progress','2025-03-10','2025-09-30','Medium'),

(27,'Incident Response Platform','Security','Noah Green',240000,'In Progress','2025-02-01','2025-12-15','Critical'),

(28,'Risk Assessment Engine','Compliance','Uma Reed',150000,'In Progress','2025-03-01','2025-11-30','High'),

(29,'Supply Chain Dashboard','Operations','Cody Murphy',115000,'Completed','2024-05-15','2024-12-15','Medium'),

(30,'LLM Knowledge Assistant','IT','Charlie Brown',320000,'In Progress','2025-01-01','2025-12-31','Critical');