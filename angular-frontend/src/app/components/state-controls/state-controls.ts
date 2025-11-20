import { Component, Input, Output, EventEmitter } from '@angular/core';
import { CommonModule } from '@angular/common';
import { PortraitState, StateInfo } from '../../models/portrait.model';

@Component({
  selector: 'app-state-controls',
  imports: [CommonModule],
  templateUrl: './state-controls.html',
  styleUrl: './state-controls.scss',
})
export class StateControls {
  @Input() stateInfo?: StateInfo;
  @Input() portraitName?: string;
  @Output() transitionRequest = new EventEmitter<PortraitState>();
  @Output() simulateDetection = new EventEmitter<void>();

  states: PortraitState[] = ['IDLE', 'NOTICING', 'GREETING', 'RETURNING', 'SLEEPING'];

  getStateClass(state: PortraitState): string {
    return `state-${state.toLowerCase()}`;
  }

  isCurrentState(state: PortraitState): boolean {
    return this.stateInfo?.current_state === state;
  }

  onTransitionClick(state: PortraitState): void {
    this.transitionRequest.emit(state);
  }

  onSimulateClick(): void {
    this.simulateDetection.emit();
  }

  getFormattedDuration(): string {
    if (!this.stateInfo) return '0.0s';
    return `${this.stateInfo.state_duration.toFixed(1)}s`;
  }
}
