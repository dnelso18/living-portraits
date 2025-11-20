import { Component, Input } from '@angular/core';
import { CommonModule } from '@angular/common';
import { Activity } from '../../models/portrait.model';

@Component({
  selector: 'app-activity-log',
  imports: [CommonModule],
  templateUrl: './activity-log.html',
  styleUrl: './activity-log.scss',
})
export class ActivityLog {
  @Input() activities: Activity[] = [];

  formatTime(timestamp: string): string {
    return new Date(timestamp).toLocaleTimeString();
  }

  getStateClass(state: string): string {
    return `state-${state.toLowerCase()}`;
  }
}
