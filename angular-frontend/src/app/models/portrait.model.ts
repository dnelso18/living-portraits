export interface Portrait {
  id: number;
  name: string;
  source_image_path: string;
  source_nobg_path?: string;
  description?: string;
  personality?: string;
  mood?: string;
  scene_id?: number;
  created_at: string;
  is_active: boolean;
}

export interface AnimationClip {
  id: number;
  portrait_id: number;
  clip_name: string;
  state_type: PortraitState;
  audio_path: string;
  video_path?: string;
  duration_seconds: number;
  is_generated: boolean;
  metadata?: any;
}

export interface StateInfo {
  current_state: PortraitState;
  state_duration: number;
  greeting_count_last_hour: number;
  can_greet: boolean;
}

export interface Activity {
  id: number;
  portrait_id: number;
  state: PortraitState;
  trigger_type?: string;
  started_at: string;
  ended_at?: string;
}

export type PortraitState = 'IDLE' | 'NOTICING' | 'GREETING' | 'RETURNING' | 'SLEEPING';
export type TriggerType = 'MANUAL' | 'MOTION_DETECTED' | 'COMPLETED' | 'TIMEOUT';

export interface Scene {
  id: number;
  name: string;
  description: string;
  image_path: string;
  thumbnail_path?: string;
  style: SceneStyle;
  lighting?: SceneLighting;
  time_of_day?: TimeOfDay;
  created_at: string;
  metadata?: any;
}

export type SceneStyle = 'photorealistic' | 'artistic' | 'anime' | 'cinematic' | 'fantasy';
export type SceneLighting = 'natural' | 'dramatic' | 'moody' | 'sunny' | 'soft' | 'golden_hour';
export type TimeOfDay = 'morning' | 'afternoon' | 'evening' | 'night';

export interface CreatePortraitRequest {
  name: string;
  source_image_path: string;
  description?: string;
  personality?: string;
  mood?: string;
  scene_id?: number;
  scene_description?: string;
  scene_style?: SceneStyle;
  scene_lighting?: SceneLighting;
  scene_time_of_day?: TimeOfDay;
  remove_background?: boolean;
}

export interface GenerateSceneRequest {
  name: string;
  description: string;
  style?: SceneStyle;
  lighting?: SceneLighting;
  time_of_day?: TimeOfDay;
  width?: number;
  height?: number;
  num_inference_steps?: number;
  guidance_scale?: number;
  seed?: number;
}

export interface ApiResponse<T> {
  success: boolean;
  error?: string;
  [key: string]: any;
}
