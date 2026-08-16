export interface User {
  id: string;
  name: string;
  email: string;
  created_at: string;
}

export type MeetingStatus = "UPLOADED" | "PROCESSING" | "COMPLETED" | "FAILED";
export type MeetingFileType = "AUDIO" | "VIDEO";

export interface Meeting {
  id: string;
  title: string;
  file_type: MeetingFileType;
  original_filename: string;
  duration_seconds: number | null;
  status: MeetingStatus;
  failure_reason: string | null;
  created_at: string;
  updated_at: string;
}

export interface MeetingListResponse {
  meetings: Meeting[];
  total: number;
}

export interface TranscriptSegment {
  start: number;
  end: number;
  speaker: string | null;
  text: string;
}

export interface Transcript {
  full_text: string;
  language: string | null;
  segments: TranscriptSegment[] | null;
  summary_overview: string | null;
  summary_main_topics: string[] | null;
  summary_discussion_points: string[] | null;
  summary_conclusions: string[] | null;
  summary_key_takeaways: string[] | null;
}

export interface ActionItem {
  id: string;
  task: string;
  assignee: string | null;
  deadline: string | null;
  context: string | null;
  confidence: number | null;
}

export interface Decision {
  id: string;
  decision: string;
  context: string | null;
  supporting_discussion: string | null;
  timestamp_seconds: number | null;
}

export interface MeetingDetail extends Meeting {
  transcript: Transcript | null;
  action_items: ActionItem[];
  decisions: Decision[];
}

export interface SearchResultItem {
  meeting_id: string;
  chunk_text: string;
  similarity_score: number;
  timestamp_seconds: number | null;
}

export interface SearchResponse {
  query: string;
  results: SearchResultItem[];
}

export interface Analytics {
  total_meetings: number;
  uploaded_meetings: number;
  processing_meetings: number;
  completed_meetings: number;
  failed_meetings: number;
  total_duration_seconds: number;
  search_count: number;
  member_since: string;
  most_recent_meeting_at: string | null;
}

export interface ApiErrorBody {
  error: {
    code: string;
    message: string;
  };
}
