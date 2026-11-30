export interface User {
  id: number
  username: string
  email: string
  is_active: boolean
  is_admin: boolean
  created_at: string
  updated_at: string
}

export interface WebhookEvent {
  id: number
  source: string
  external_event_id: string | null
  event_type: string
  payload: Record<string, unknown>
  status: string
  received_at: string
  message?: string
}

export interface Destination {
  id: number
  name: string
  url: string
  description: string | null
  is_active: boolean
  created_at: string
  updated_at: string
}

export interface DeliveryAttempt {
  id: number
  delivery_id: number
  attempt_number: number
  response_status_code: number | null
  response_body: string | null
  error_message: string | null
  duration_ms: number | null
  attempted_at: string
}

export interface Delivery {
  id: number
  event_id: number
  destination_id: number
  status: string
  attempt_count: number
  response_status_code: number | null
  response_body: string | null
  error_message: string | null
  started_at: string | null
  completed_at: string | null
  duration_ms: number | null
  next_retry_at: string | null
  created_at: string
  updated_at: string
  attempts?: DeliveryAttempt[]
}

export interface DashboardStats {
  total_events: number
  events_today: number
  total_deliveries: number
  delivery_success_rate: number
  total_destinations: number
  active_destinations: number
  failed_deliveries: number
  pending_deliveries: number
}

export interface PaginatedResponse<T> {
  items: T[]
  total: number
}

export interface LoginResponse {
  access_token: string
  token_type: string
}
