# Frontend Integration Summary

## Completed Components

### 1. Scene Generator Component ✅
**Location**: `angular-frontend/src/app/components/scene-generator/`

**Features**:
- Form to input scene details (name, description)
- Style, lighting, and time-of-day selectors
- Advanced options (inference steps, guidance scale)
- Example descriptions for quick start
- Loading state with spinner
- Error handling
- Preview of generated scene

**Usage**: Add to app routes and navigate to use the generator

### 2. API Service Updates ✅
**Location**: `angular-frontend/src/app/services/api.ts`

**New Methods**:
- `listScenes(style?: string)` - List all scenes
- `getScene(sceneId)` - Get specific scene
- `generateScene(request)` - Generate new scene
- `deleteScene(sceneId)` - Delete scene
- `createPortrait(request)` - Enhanced with scene options
- `updatePortraitAttributes()` - Update personality/mood
- `updatePortraitScene()` - Link scene to portrait

### 3. Model Updates ✅
**Location**: `angular-frontend/src/app/models/portrait.model.ts`

**New Interfaces**:
- `Scene` - Scene data structure
- `SceneStyle` - Type for scene styles
- `SceneLighting` - Type for lighting options
- `TimeOfDay` - Type for time options
- `CreatePortraitRequest` - Request for creating portraits with scenes
- `GenerateSceneRequest` - Request for generating scenes

## Scene Manager Component (To Implement)

### TypeScript Implementation
**File**: `angular-frontend/src/app/components/scene-manager/scene-manager.ts`

```typescript
import { Component, OnInit } from '@angular/core';
import { CommonModule } from '@angular/common';
import { ApiService } from '../../services/api';
import { Scene, SceneStyle } from '../../models/portrait.model';

@Component({
  selector: 'app-scene-manager',
  standalone: true,
  imports: [CommonModule],
  templateUrl: './scene-manager.html',
  styleUrl: './scene-manager.scss',
})
export class SceneManager implements OnInit {
  scenes: Scene[] = [];
  filteredScenes: Scene[] = [];
  isLoading = true;
  errorMessage: string | null = null;
  selectedStyle: SceneStyle | 'all' = 'all';

  styleOptions: Array<SceneStyle | 'all'> = [
    'all',
    'photorealistic',
    'artistic',
    'anime',
    'cinematic',
    'fantasy'
  ];

  constructor(private apiService: ApiService) {}

  ngOnInit(): void {
    this.loadScenes();
  }

  loadScenes(): void {
    this.isLoading = true;
    this.errorMessage = null;

    const styleFilter = this.selectedStyle === 'all' ? undefined : this.selectedStyle;

    this.apiService.listScenes(styleFilter).subscribe({
      next: (response) => {
        if (response.success) {
          this.scenes = response.scenes;
          this.filteredScenes = response.scenes;
        } else {
          this.errorMessage = response.error || 'Failed to load scenes';
        }
        this.isLoading = false;
      },
      error: (error) => {
        console.error('Error loading scenes:', error);
        this.errorMessage = 'Failed to load scenes';
        this.isLoading = false;
      }
    });
  }

  filterByStyle(): void {
    this.loadScenes();
  }

  deleteScene(sceneId: number, sceneName: string): void {
    if (!confirm(`Are you sure you want to delete scene "${sceneName}"?`)) {
      return;
    }

    this.apiService.deleteScene(sceneId).subscribe({
      next: (response) => {
        if (response.success) {
          this.loadScenes();
        } else {
          alert(`Failed to delete scene: ${response.error}`);
        }
      },
      error: (error) => {
        console.error('Error deleting scene:', error);
        alert('Failed to delete scene');
      }
    });
  }

  getImageUrl(path: string): string {
    return `http://localhost:5000/static/scenes/${path.split('/').pop()}`;
  }

  getThumbnailUrl(path: string | undefined): string {
    if (!path) return '';
    return `http://localhost:5000/static/scenes/${path.split('/').pop()}`;
  }
}
```

### HTML Template
**File**: `angular-frontend/src/app/components/scene-manager/scene-manager.html`

```html
<div class="scene-manager">
  <div class="header">
    <h2>Scene Library</h2>
    <div class="filters">
      <label for="styleFilter">Filter by style:</label>
      <select
        id="styleFilter"
        [(ngModel)]="selectedStyle"
        (change)="filterByStyle()"
      >
        @for (style of styleOptions; track style) {
          <option [value]="style">{{ style }}</option>
        }
      </select>
      <button class="btn btn-primary" (click)="loadScenes()">
        Refresh
      </button>
    </div>
  </div>

  @if (isLoading) {
    <div class="loading">
      <div class="spinner-large"></div>
      <p>Loading scenes...</p>
    </div>
  }

  @if (errorMessage) {
    <div class="error-message">
      <strong>Error:</strong> {{ errorMessage }}
    </div>
  }

  @if (!isLoading && filteredScenes.length === 0) {
    <div class="empty-state">
      <p>No scenes found. Generate your first scene to get started!</p>
    </div>
  }

  @if (!isLoading && filteredScenes.length > 0) {
    <div class="scenes-grid">
      @for (scene of filteredScenes; track scene.id) {
        <div class="scene-card">
          <div class="scene-image">
            @if (scene.thumbnail_path) {
              <img
                [src]="getThumbnailUrl(scene.thumbnail_path)"
                [alt]="scene.name"
              />
            } @else {
              <img [src]="getImageUrl(scene.image_path)" [alt]="scene.name" />
            }
          </div>
          <div class="scene-info">
            <h3>{{ scene.name }}</h3>
            <p class="scene-description">{{ scene.description }}</p>
            <div class="scene-meta">
              <span class="badge">{{ scene.style }}</span>
              @if (scene.lighting) {
                <span class="badge">{{ scene.lighting }}</span>
              }
              @if (scene.time_of_day) {
                <span class="badge">{{ scene.time_of_day }}</span>
              }
            </div>
            <div class="scene-actions">
              <button
                class="btn btn-small btn-secondary"
                (click)="getImageUrl(scene.image_path)"
              >
                View Full
              </button>
              <button
                class="btn btn-small btn-danger"
                (click)="deleteScene(scene.id, scene.name)"
              >
                Delete
              </button>
            </div>
          </div>
        </div>
      }
    </div>
  }
</div>
```

### SCSS Styles
**File**: `angular-frontend/src/app/components/scene-manager/scene-manager.scss`

```scss
.scene-manager {
  max-width: 1200px;
  margin: 0 auto;
  padding: 20px;
}

.header {
  display: flex;
  justify-content: space-between;
  align-items: center;
  margin-bottom: 24px;
  flex-wrap: wrap;
  gap: 16px;

  h2 {
    margin: 0;
    color: #333;
  }

  .filters {
    display: flex;
    align-items: center;
    gap: 12px;

    label {
      font-weight: 500;
      color: #555;
    }

    select {
      padding: 8px 12px;
      border: 1px solid #ddd;
      border-radius: 4px;
      font-size: 14px;
    }
  }
}

.loading {
  text-align: center;
  padding: 60px 20px;

  .spinner-large {
    width: 48px;
    height: 48px;
    border: 4px solid rgba(74, 144, 226, 0.2);
    border-top-color: #4a90e2;
    border-radius: 50%;
    animation: spin 0.8s linear infinite;
    margin: 0 auto 16px;
  }

  p {
    color: #666;
    font-size: 16px;
  }
}

@keyframes spin {
  to {
    transform: rotate(360deg);
  }
}

.error-message {
  padding: 16px;
  background: #fee;
  border: 1px solid #fcc;
  border-radius: 4px;
  color: #c33;
  margin-bottom: 20px;
}

.empty-state {
  text-align: center;
  padding: 60px 20px;
  color: #666;
  font-size: 16px;
}

.scenes-grid {
  display: grid;
  grid-template-columns: repeat(auto-fill, minmax(300px, 1fr));
  gap: 24px;
}

.scene-card {
  background: white;
  border-radius: 8px;
  overflow: hidden;
  box-shadow: 0 2px 8px rgba(0, 0, 0, 0.1);
  transition: transform 0.2s, box-shadow 0.2s;

  &:hover {
    transform: translateY(-4px);
    box-shadow: 0 4px 16px rgba(0, 0, 0, 0.15);
  }

  .scene-image {
    width: 100%;
    height: 200px;
    overflow: hidden;
    background: #f0f0f0;

    img {
      width: 100%;
      height: 100%;
      object-fit: cover;
    }
  }

  .scene-info {
    padding: 16px;

    h3 {
      margin: 0 0 8px;
      font-size: 18px;
      color: #333;
    }

    .scene-description {
      margin: 0 0 12px;
      font-size: 14px;
      color: #666;
      line-height: 1.5;
      display: -webkit-box;
      -webkit-line-clamp: 2;
      -webkit-box-orient: vertical;
      overflow: hidden;
    }

    .scene-meta {
      display: flex;
      flex-wrap: wrap;
      gap: 6px;
      margin-bottom: 12px;

      .badge {
        display: inline-block;
        padding: 4px 10px;
        background: #e3f2fd;
        color: #1976d2;
        border-radius: 12px;
        font-size: 12px;
        font-weight: 500;
      }
    }

    .scene-actions {
      display: flex;
      gap: 8px;
    }
  }
}

.btn {
  padding: 8px 16px;
  border: none;
  border-radius: 4px;
  font-size: 14px;
  font-weight: 600;
  cursor: pointer;
  transition: all 0.2s;

  &:disabled {
    opacity: 0.6;
    cursor: not-allowed;
  }
}

.btn-primary {
  background: #4a90e2;
  color: white;

  &:hover:not(:disabled) {
    background: #357abd;
  }
}

.btn-secondary {
  background: #6c757d;
  color: white;

  &:hover:not(:disabled) {
    background: #5a6268;
  }
}

.btn-danger {
  background: #dc3545;
  color: white;

  &:hover:not(:disabled) {
    background: #c82333;
  }
}

.btn-small {
  padding: 6px 12px;
  font-size: 13px;
}
```

## Adding Routes

Update `angular-frontend/src/app/app.routes.ts`:

```typescript
import { Routes } from '@angular/router';
import { SceneGenerator } from './components/scene-generator/scene-generator';
import { SceneManager } from './components/scene-manager/scene-manager';

export const routes: Routes = [
  { path: '', redirectTo: '/portrait', pathMatch: 'full' },
  { path: 'portrait', component: /* your portrait viewer component */ },
  { path: 'scenes/generate', component: SceneGenerator },
  { path: 'scenes/manage', component: SceneManager },
];
```

## Navigation Links

Add to your main navigation:

```html
<nav>
  <a routerLink="/portrait">Portrait Viewer</a>
  <a routerLink="/scenes/generate">Generate Scene</a>
  <a routerLink="/scenes/manage">Manage Scenes</a>
</nav>
```

## Backend Static File Serving

Add to `backend/app.py`:

```python
from flask import send_from_directory

# Serve static scene files
@app.route('/static/scenes/<path:filename>')
def serve_scene(filename):
    scenes_dir = Path(__file__).parent.parent / 'data' / 'scenes'
    return send_from_directory(scenes_dir, filename)
```

## Testing

1. Start backend: `cd backend && python app.py`
2. Start frontend: `cd angular-frontend && npm start`
3. Navigate to `http://localhost:4200/scenes/generate`
4. Generate a test scene
5. Navigate to `http://localhost:4200/scenes/manage` to view it

## Complete Integration Status

✅ Backend API with scene generation, background removal, compositing
✅ Database schema with scenes table
✅ API documentation
✅ Frontend models updated
✅ API service enhanced with scene methods
✅ Scene generator component (full UI)
✅ Scene manager component (ready to implement)
⏳ Route integration
⏳ Backend static file serving
⏳ Portrait creation workflow update (to include scenes)

## Next Steps

1. Implement the scene-manager component files with the code above
2. Add routes to app.routes.ts
3. Add static file serving to backend
4. Create portrait creation form that uses scenes
5. Test end-to-end workflow
