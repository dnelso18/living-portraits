import { Injectable } from '@angular/core';
import { HttpClient } from '@angular/common/http';
import { Observable } from 'rxjs';
import {
  Portrait,
  AnimationClip,
  StateInfo,
  Activity,
  PortraitState,
  TriggerType,
  ApiResponse,
  Scene,
  CreatePortraitRequest,
  GenerateSceneRequest
} from '../models/portrait.model';

@Injectable({
  providedIn: 'root',
})
export class ApiService {
  private readonly API_BASE = 'http://localhost:5000/api';

  constructor(private http: HttpClient) {}

  // Portrait Management
  getPortrait(portraitId: number): Observable<ApiResponse<Portrait>> {
    return this.http.get<ApiResponse<Portrait>>(`${this.API_BASE}/portraits/${portraitId}`);
  }

  listPortraits(): Observable<ApiResponse<Portrait[]>> {
    return this.http.get<ApiResponse<Portrait[]>>(`${this.API_BASE}/portraits`);
  }

  // State Management
  getCurrentState(portraitId: number): Observable<ApiResponse<StateInfo>> {
    return this.http.get<ApiResponse<StateInfo>>(`${this.API_BASE}/portraits/${portraitId}/state`);
  }

  getCurrentClip(portraitId: number): Observable<ApiResponse<AnimationClip>> {
    return this.http.get<ApiResponse<AnimationClip>>(`${this.API_BASE}/portraits/${portraitId}/current-clip`);
  }

  transitionToState(portraitId: number, toState: PortraitState, trigger: TriggerType = 'MANUAL'): Observable<ApiResponse<any>> {
    return this.http.post<ApiResponse<any>>(`${this.API_BASE}/portraits/${portraitId}/transition`, {
      to_state: toState,
      trigger: trigger
    });
  }

  // Detection
  triggerMotionDetection(portraitId: number, confidence: number = 0.8, personCount: number = 1): Observable<ApiResponse<any>> {
    return this.http.post<ApiResponse<any>>(`${this.API_BASE}/detection/motion`, {
      portrait_id: portraitId,
      confidence: confidence,
      person_count: personCount
    });
  }

  // Activity Log
  getActivityLog(portraitId: number, limit: number = 10): Observable<ApiResponse<Activity[]>> {
    return this.http.get<ApiResponse<Activity[]>>(`${this.API_BASE}/portraits/${portraitId}/activity?limit=${limit}`);
  }

  // Video URL
  getVideoUrl(clipId: number): string {
    return `${this.API_BASE}/video/${clipId}`;
  }

  // Health Check
  healthCheck(): Observable<ApiResponse<any>> {
    return this.http.get<ApiResponse<any>>(`${this.API_BASE}/health`);
  }

  // Scene Management
  listScenes(style?: string): Observable<ApiResponse<{ scenes: Scene[] }>> {
    const url = style ? `${this.API_BASE}/scenes?style=${style}` : `${this.API_BASE}/scenes`;
    return this.http.get<ApiResponse<{ scenes: Scene[] }>>(url);
  }

  getScene(sceneId: number): Observable<ApiResponse<{ scene: Scene }>> {
    return this.http.get<ApiResponse<{ scene: Scene }>>(`${this.API_BASE}/scenes/${sceneId}`);
  }

  generateScene(request: GenerateSceneRequest): Observable<ApiResponse<{ scene_id: number; image_path: string; thumbnail_path?: string }>> {
    return this.http.post<ApiResponse<{ scene_id: number; image_path: string; thumbnail_path?: string }>>(
      `${this.API_BASE}/scenes/generate`,
      request
    );
  }

  deleteScene(sceneId: number): Observable<ApiResponse<{ message: string }>> {
    return this.http.delete<ApiResponse<{ message: string }>>(`${this.API_BASE}/scenes/${sceneId}`);
  }

  // Portrait Creation with Scene
  createPortrait(request: CreatePortraitRequest): Observable<ApiResponse<{ portrait_id: number; scene_id?: number; scene_path?: string; nobg_path?: string }>> {
    return this.http.post<ApiResponse<{ portrait_id: number; scene_id?: number; scene_path?: string; nobg_path?: string }>>(
      `${this.API_BASE}/portraits`,
      request
    );
  }

  // Portrait Attributes
  updatePortraitAttributes(portraitId: number, personality?: string, mood?: string): Observable<ApiResponse<{ message: string }>> {
    return this.http.put<ApiResponse<{ message: string }>>(
      `${this.API_BASE}/portraits/${portraitId}/update-attributes`,
      { personality, mood }
    );
  }

  updatePortraitScene(portraitId: number, sceneId: number | null): Observable<ApiResponse<{ message: string }>> {
    return this.http.put<ApiResponse<{ message: string }>>(
      `${this.API_BASE}/portraits/${portraitId}/update-scene`,
      { scene_id: sceneId }
    );
  }
}
