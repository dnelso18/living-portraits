import { Component } from '@angular/core';
import { CommonModule } from '@angular/common';
import { FormsModule } from '@angular/forms';
import { ApiService } from '../../services/api';
import {
  GenerateSceneRequest,
  SceneStyle,
  SceneLighting,
  TimeOfDay
} from '../../models/portrait.model';

@Component({
  selector: 'app-scene-generator',
  standalone: true,
  imports: [CommonModule, FormsModule],
  templateUrl: './scene-generator.html',
  styleUrl: './scene-generator.scss',
})
export class SceneGenerator {
  // Form data
  sceneName = '';
  sceneDescription = '';
  style: SceneStyle = 'photorealistic';
  lighting: SceneLighting = 'natural';
  timeOfDay: TimeOfDay = 'afternoon';
  numInferenceSteps = 30;
  guidanceScale = 7.5;

  // Options
  styleOptions: SceneStyle[] = ['photorealistic', 'artistic', 'anime', 'cinematic', 'fantasy'];
  lightingOptions: SceneLighting[] = ['natural', 'dramatic', 'moody', 'sunny', 'soft', 'golden_hour'];
  timeOptions: TimeOfDay[] = ['morning', 'afternoon', 'evening', 'night'];

  // State
  isGenerating = false;
  generatedSceneId: number | null = null;
  generatedImagePath: string | null = null;
  errorMessage: string | null = null;

  // Example descriptions
  exampleDescriptions = [
    'medieval castle interior with stone walls, torches, and dramatic lighting',
    'cozy library with bookshelves, reading chair, and warm fireplace',
    'beautiful garden with colorful flowers, trees, and a fountain',
    'modern office with large windows, desk, and city skyline view',
    'mystical forest with ancient trees, glowing mushrooms, and fog',
    'elegant ballroom with chandeliers, marble floors, and grand staircase'
  ];

  constructor(private apiService: ApiService) {}

  useExampleDescription(description: string): void {
    this.sceneDescription = description;
  }

  generateScene(): void {
    if (!this.sceneName.trim()) {
      this.errorMessage = 'Please provide a scene name';
      return;
    }

    if (!this.sceneDescription.trim()) {
      this.errorMessage = 'Please provide a scene description';
      return;
    }

    this.isGenerating = true;
    this.errorMessage = null;
    this.generatedSceneId = null;
    this.generatedImagePath = null;

    const request: GenerateSceneRequest = {
      name: this.sceneName,
      description: this.sceneDescription,
      style: this.style,
      lighting: this.lighting,
      time_of_day: this.timeOfDay,
      num_inference_steps: this.numInferenceSteps,
      guidance_scale: this.guidanceScale
    };

    this.apiService.generateScene(request).subscribe({
      next: (response) => {
        if (response.success) {
          this.generatedSceneId = response['scene_id'];
          this.generatedImagePath = response['image_path'];
          console.log('Scene generated successfully:', response);
        } else {
          this.errorMessage = response.error || 'Failed to generate scene';
        }
        this.isGenerating = false;
      },
      error: (error) => {
        console.error('Error generating scene:', error);
        this.errorMessage = error.error?.error || 'Failed to generate scene';
        this.isGenerating = false;
      }
    });
  }

  reset(): void {
    this.sceneName = '';
    this.sceneDescription = '';
    this.style = 'photorealistic';
    this.lighting = 'natural';
    this.timeOfDay = 'afternoon';
    this.numInferenceSteps = 30;
    this.guidanceScale = 7.5;
    this.generatedSceneId = null;
    this.generatedImagePath = null;
    this.errorMessage = null;
  }

  getImageUrl(path: string): string {
    // Convert backend path to accessible URL
    return `http://localhost:5000/static/scenes/${path.split('/').pop()}`;
  }
}
