CREATE TABLE support (
 id INTEGER PRIMARY KEY AUTOINCREMENT,
 thread TEXT NOT NULL,
 staff INTEGER NOT NULL,
 body TEXT NOT NULL,
 sent INTEGER NOT NULL,
 sender TEXT NOT NULL
);
--> statement-breakpoint
CREATE INDEX support_thread ON support(thread,id);
--> statement-breakpoint
CREATE INDEX support_rate ON support(sender,sent);
