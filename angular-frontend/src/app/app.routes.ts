import { Routes } from '@angular/router';
import { SceneGenerator } from './components/scene-generator/scene-generator';

export const routes: Routes = [
  { path: '', redirectTo: '/scenes/generate', pathMatch: 'full' },
  { path: 'scenes/generate', component: SceneGenerator },
];
