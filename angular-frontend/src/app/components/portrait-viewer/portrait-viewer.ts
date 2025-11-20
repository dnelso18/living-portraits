import { Component, Input, OnChanges, SimpleChanges, ViewChild, ElementRef } from '@angular/core';
import { CommonModule } from '@angular/common';
import { AnimationClip, PortraitState } from '../../models/portrait.model';
import { ApiService } from '../../services/api';

@Component({
  selector: 'app-portrait-viewer',
  imports: [CommonModule],
  templateUrl: './portrait-viewer.html',
  styleUrl: './portrait-viewer.scss',
})
export class PortraitViewer implements OnChanges {
  @Input() clip?: AnimationClip;
  @Input() currentState?: PortraitState;
  @ViewChild('videoElement', { static: false }) videoElement?: ElementRef<HTMLVideoElement>;

  videoUrl?: string;
  isLoading = false;

  constructor(private apiService: ApiService) {}

  ngOnChanges(changes: SimpleChanges): void {
    if (changes['clip'] && this.clip) {
      this.loadVideo();
    }
  }

  loadVideo(): void {
    if (!this.clip) return;

    this.isLoading = true;
    this.videoUrl = this.apiService.getVideoUrl(this.clip.id);

    // Wait for video element to be ready
    setTimeout(() => {
      if (this.videoElement?.nativeElement) {
        const video = this.videoElement.nativeElement;
        video.load();

        video.oncanplaythrough = () => {
          this.isLoading = false;
          video.play().catch(e => console.error('Play failed:', e));
        };

        // Set up looping based on state
        if (this.currentState === 'IDLE') {
          video.loop = true;
        } else {
          video.loop = false;
        }
      }
    }, 100);
  }

  onVideoEnded(): void {
    // Emit event to parent component to load next clip
    console.log('Video ended');
  }
}
