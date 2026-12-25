CREATE TABLE token_records (
	ord_id INTEGER NOT NULL, 
	last_updated DATETIME, 
	created_at DATETIME, 
	expires_at DATETIME, 
	flag_valid_token BOOLEAN, 
	PRIMARY KEY (ord_id)
);
CREATE INDEX ix_token_records_ord_id ON token_records (ord_id);
CREATE TABLE notifications (
	id INTEGER NOT NULL, 
	ord_id INTEGER, 
	notification_type VARCHAR, 
	reminder_sent_at DATETIME, 
	received_at DATETIME, 
	flag_client_not_responded BOOLEAN, 
	flag_first_time BOOLEAN, 
	PRIMARY KEY (id), 
	FOREIGN KEY(ord_id) REFERENCES token_records (ord_id)
);
CREATE INDEX ix_notifications_id ON notifications (id);
