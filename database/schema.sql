CREATE DATABASE IF NOT EXISTS python_ai_assistant
  DEFAULT CHARACTER SET utf8mb4
  DEFAULT COLLATE utf8mb4_unicode_ci;

USE python_ai_assistant;

CREATE TABLE IF NOT EXISTS users (
  id BIGINT NOT NULL AUTO_INCREMENT,
  username VARCHAR(50) NOT NULL,
  email VARCHAR(120) NOT NULL,
  password_hash VARCHAR(100) NOT NULL,
  role VARCHAR(20) NOT NULL DEFAULT 'STUDENT',
  status VARCHAR(20) NOT NULL DEFAULT 'ACTIVE',
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uk_users_username (username),
  UNIQUE KEY uk_users_email (email),
  KEY idx_users_role (role),
  KEY idx_users_status (status)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS learning_modules (
  id BIGINT NOT NULL AUTO_INCREMENT,
  code VARCHAR(64) NOT NULL,
  title VARCHAR(120) NOT NULL,
  summary VARCHAR(400) NOT NULL,
  display_order INT NOT NULL,
  accent_color VARCHAR(24) NOT NULL,
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uk_learning_modules_code (code),
  KEY idx_learning_modules_order (display_order)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS quests (
  id BIGINT NOT NULL AUTO_INCREMENT,
  module_id BIGINT NOT NULL,
  code VARCHAR(64) NOT NULL,
  title VARCHAR(120) NOT NULL,
  story VARCHAR(600) NOT NULL,
  objective VARCHAR(400) NOT NULL,
  concept VARCHAR(80) NOT NULL,
  starter_code TEXT NOT NULL,
  expected_output TEXT NOT NULL,
  validation_type VARCHAR(40) NOT NULL,
  assert_script TEXT NULL,
  success_message VARCHAR(400) NOT NULL,
  display_order INT NOT NULL,
  xp_reward INT NOT NULL,
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uk_quests_code (code),
  KEY idx_quests_module_order (module_id, display_order),
  CONSTRAINT fk_quests_module FOREIGN KEY (module_id) REFERENCES learning_modules (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS quest_progress (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  quest_id BIGINT NOT NULL,
  status VARCHAR(30) NOT NULL,
  stars INT NOT NULL DEFAULT 0,
  attempts INT NOT NULL DEFAULT 0,
  hints_used INT NOT NULL DEFAULT 0,
  best_output TEXT NULL,
  completed_at TIMESTAMP(6) NULL,
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uk_quest_progress_user_quest (user_id, quest_id),
  KEY idx_quest_progress_user_status (user_id, status),
  CONSTRAINT fk_quest_progress_user FOREIGN KEY (user_id) REFERENCES users (id),
  CONSTRAINT fk_quest_progress_quest FOREIGN KEY (quest_id) REFERENCES quests (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS code_submissions (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  quest_id BIGINT NOT NULL,
  code TEXT NOT NULL,
  output TEXT NULL,
  error_message TEXT NULL,
  passed BOOLEAN NOT NULL DEFAULT FALSE,
  duration_ms BIGINT NOT NULL DEFAULT 0,
  validation_message VARCHAR(400) NOT NULL,
  hints_used INT NOT NULL DEFAULT 0,
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  KEY idx_code_submissions_user_created (user_id, created_at),
  KEY idx_code_submissions_quest_created (quest_id, created_at),
  CONSTRAINT fk_code_submissions_user FOREIGN KEY (user_id) REFERENCES users (id),
  CONSTRAINT fk_code_submissions_quest FOREIGN KEY (quest_id) REFERENCES quests (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS achievements (
  id BIGINT NOT NULL AUTO_INCREMENT,
  code VARCHAR(64) NOT NULL,
  title VARCHAR(120) NOT NULL,
  description VARCHAR(300) NOT NULL,
  icon_name VARCHAR(48) NOT NULL,
  color VARCHAR(24) NOT NULL,
  type VARCHAR(40) NOT NULL,
  threshold_value INT NOT NULL,
  PRIMARY KEY (id),
  UNIQUE KEY uk_achievements_code (code)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS student_achievements (
  id BIGINT NOT NULL AUTO_INCREMENT,
  user_id BIGINT NOT NULL,
  achievement_id BIGINT NOT NULL,
  awarded_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  UNIQUE KEY uk_student_achievement_user_badge (user_id, achievement_id),
  CONSTRAINT fk_student_achievements_user FOREIGN KEY (user_id) REFERENCES users (id),
  CONSTRAINT fk_student_achievements_achievement FOREIGN KEY (achievement_id) REFERENCES achievements (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS teacher_exercise_batches (
  id BIGINT NOT NULL AUTO_INCREMENT,
  teacher_id BIGINT NOT NULL,
  knowledge_point VARCHAR(120) NOT NULL,
  question_types_json TEXT NOT NULL,
  difficulty VARCHAR(40) NOT NULL,
  quantity INT NOT NULL,
  usage_scenario VARCHAR(120) NOT NULL,
  source VARCHAR(20) NOT NULL,
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  KEY idx_teacher_exercise_batches_teacher_updated (teacher_id, updated_at),
  CONSTRAINT fk_teacher_exercise_batches_teacher FOREIGN KEY (teacher_id) REFERENCES users (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

CREATE TABLE IF NOT EXISTS teacher_exercise_items (
  id BIGINT NOT NULL AUTO_INCREMENT,
  batch_id BIGINT NOT NULL,
  display_order INT NOT NULL,
  question_type VARCHAR(40) NOT NULL,
  title VARCHAR(160) NOT NULL,
  prompt TEXT NOT NULL,
  options_json TEXT NULL,
  answer TEXT NOT NULL,
  analysis TEXT NOT NULL,
  hint TEXT NOT NULL,
  common_mistakes_json TEXT NULL,
  starter_code TEXT NULL,
  reference_code TEXT NULL,
  test_cases_json TEXT NULL,
  expected_output TEXT NULL,
  published_quest_id BIGINT NULL,
  published_at TIMESTAMP(6) NULL,
  created_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6),
  updated_at TIMESTAMP(6) NOT NULL DEFAULT CURRENT_TIMESTAMP(6) ON UPDATE CURRENT_TIMESTAMP(6),
  PRIMARY KEY (id),
  KEY idx_teacher_exercise_items_batch_order (batch_id, display_order),
  KEY idx_teacher_exercise_items_published_quest (published_quest_id),
  CONSTRAINT fk_teacher_exercise_items_batch FOREIGN KEY (batch_id) REFERENCES teacher_exercise_batches (id),
  CONSTRAINT fk_teacher_exercise_items_published_quest FOREIGN KEY (published_quest_id) REFERENCES quests (id)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;
