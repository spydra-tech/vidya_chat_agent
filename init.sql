-- Database initialization script for Vidya Chat Agent
-- This script runs when the PostgreSQL container starts

-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";

-- Create indexes for better performance
CREATE INDEX IF NOT EXISTS idx_chat_messages_created_at ON chat_messages(created_at);
CREATE INDEX IF NOT EXISTS idx_chat_messages_user_id ON chat_messages(user_id);
CREATE INDEX IF NOT EXISTS idx_knowledge_base_subject_topic ON knowledge_base(subject, topic);
CREATE INDEX IF NOT EXISTS idx_learning_sessions_user_chatroom ON learning_sessions(user_id, chatroom_id);

-- Insert some sample data for testing
INSERT INTO users (id, username, email, created_at, is_active) VALUES
    (uuid_generate_v4(), 'demo_user', 'demo@vidya.com', NOW(), true),
    (uuid_generate_v4(), 'test_student', 'student@vidya.com', NOW(), true)
ON CONFLICT (username) DO NOTHING;

-- Insert sample knowledge base entries
INSERT INTO knowledge_base (id, chatroom_id, subject, topic, content, content_type, difficulty, source, tags, created_at) VALUES
    (uuid_generate_v4(), 'python_1', 'python', 'functions', 'Functions in Python are blocks of reusable code that perform specific tasks. They are defined using the def keyword and can accept parameters and return values.', 'text', 'beginner', 'Python Documentation', '["functions", "basics", "programming"]', NOW()),
    (uuid_generate_v4(), 'python_1', 'python', 'decorators', 'Decorators are a way to modify or enhance functions without changing their core functionality. They use the @ symbol and are a powerful feature of Python.', 'text', 'intermediate', 'Python Documentation', '["decorators", "advanced", "functions"]', NOW()),
    (uuid_generate_v4(), 'javascript_1', 'javascript', 'async_await', 'Async/await is a modern way to handle asynchronous operations in JavaScript. It makes asynchronous code look and behave more like synchronous code.', 'text', 'intermediate', 'MDN Web Docs', '["async", "javascript", "es6"]', NOW()),
    (uuid_generate_v4(), 'dsa_1', 'dsa', 'binary_search', 'Binary search is an efficient algorithm for finding an element in a sorted array. It has O(log n) time complexity and works by repeatedly dividing the search interval in half.', 'text', 'beginner', 'Algorithm Textbook', '["algorithms", "search", "efficiency"]', NOW())
ON CONFLICT DO NOTHING;

-- Create a view for chatroom statistics
CREATE OR REPLACE VIEW chatroom_stats AS
SELECT 
    c.room_id,
    c.subject,
    c.title,
    c.created_at,
    COUNT(cm.id) as message_count,
    COUNT(DISTINCT cm.user_id) as unique_users,
    c.enable_rag,
    c.is_public
FROM chatrooms c
LEFT JOIN chat_messages cm ON c.room_id = cm.chatroom_id
GROUP BY c.room_id, c.subject, c.title, c.created_at, c.enable_rag, c.is_public;

-- Grant permissions
GRANT ALL PRIVILEGES ON ALL TABLES IN SCHEMA public TO postgres;
GRANT ALL PRIVILEGES ON ALL SEQUENCES IN SCHEMA public TO postgres;
