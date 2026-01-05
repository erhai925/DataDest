export interface User {
  id: number
  username: string
  email: string
  full_name?: string
  department?: string
  role: 'admin' | 'auditor' | 'approver' | 'operator' | 'user'
  is_active: boolean
  created_at: string
}

export interface LoginRequest {
  username: string
  password: string
  captcha_id: string
  captcha_code: string
}

export interface DestructionTask {
  id: number
  task_name: string
  description?: string
  data_type: string
  data_sensitivity: 'normal' | 'sensitive' | 'highly_sensitive'
  device_id?: string
  data_path?: string
  data_size?: number
  metadata?: Record<string, any>
  destruction_method?: string
  overwrite_rounds: number
  standard_compliance?: string
  policy_id?: number
  status: 'pending' | 'approved' | 'rejected' | 'in_progress' | 'completed' | 'failed' | 'cancelled'
  creator_id: number
  approver_id?: number
  approval_comment?: string
  executor_id?: number
  started_at?: string
  completed_at?: string
  execution_log?: string
  error_message?: string
  verification_passed: boolean
  verification_report?: Record<string, any>
  created_at: string
  updated_at: string
  department?: string
  project?: string
  data_tags?: string[]
}

export interface DestructionCertificate {
  id: number
  certificate_id: string
  task_id: number
  destruction_time: string
  operator_id: number
  operator_name: string
  device_id?: string
  data_type: string
  destruction_method: string
  standard_compliance?: string
  overwrite_rounds?: number
  verification_passed: boolean
  verification_report: Record<string, any>
  verification_details?: string
  previous_hash?: string
  current_hash: string
  merkle_root?: string
  metadata?: Record<string, any>
  is_valid: boolean
  created_at: string
}

export interface DestructionPolicy {
  id: number
  policy_name: string
  description?: string
  data_sensitivity?: 'normal' | 'sensitive' | 'highly_sensitive'
  department?: string
  project?: string
  data_tags?: string[]
  data_types?: string[]
  destruction_method: string
  overwrite_rounds: number
  standard_compliance?: string
  require_approval: boolean
  approval_roles?: string[]
  verify_after_destruction: boolean
  status: 'active' | 'inactive'
  priority: number
  created_at: string
  updated_at: string
}

export interface AuditLog {
  id: number
  action: string
  user_id: number
  username: string
  resource_type?: string
  resource_id?: number
  description?: string
  details?: Record<string, any>
  ip_address?: string
  user_agent?: string
  created_at: string
}

export interface SystemConfig {
  id: number
  config_key: string
  config_value?: string
  config_type: string
  description?: string
  is_public: boolean
  created_at: string
  updated_at: string
}

export interface SystemLogo {
  id: number
  logo_type: 'header' | 'favicon'
  file_path: string
  file_name: string
  file_size?: number
  mime_type?: string
  uploaded_by?: number
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface VerificationReport {
  task_id?: number
  verification_time?: string
  target: string
  target_type: 'device' | 'file'
  verification_passed: boolean
  tools_used: string[]
  tools_count: number
  recovered_files_count: number
  recovered_data_size: number
  summary: string
  detailed_results: Record<string, any>
  recommendation: string
}

export interface VerificationTool {
  available: boolean
  command: string
}





