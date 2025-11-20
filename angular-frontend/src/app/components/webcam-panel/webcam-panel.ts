import { Component, ViewChild, ElementRef } from '@angular/core';
import { CommonModule } from '@angular/common';

@Component({
  selector: 'app-webcam-panel',
  imports: [CommonModule],
  templateUrl: './webcam-panel.html',
  styleUrl: './webcam-panel.scss',
})
export class WebcamPanel {
  @ViewChild('webcamVideo', { static: false }) webcamVideo?: ElementRef<HTMLVideoElement>;

  isActive = false;
  stream?: MediaStream;

  async startWebcam(): Promise<void> {
    try {
      this.stream = await navigator.mediaDevices.getUserMedia({ video: { width: 640, height: 480 } });

      if (this.webcamVideo?.nativeElement) {
        this.webcamVideo.nativeElement.srcObject = this.stream;
      }

      this.isActive = true;
    } catch (error) {
      console.error('Failed to access webcam:', error);
      alert('Failed to access webcam');
    }
  }

  stopWebcam(): void {
    if (this.stream) {
      this.stream.getTracks().forEach(track => track.stop());
      this.stream = undefined;

      if (this.webcamVideo?.nativeElement) {
        this.webcamVideo.nativeElement.srcObject = null;
      }

      this.isActive = false;
    }
  }

  ngOnDestroy(): void {
    this.stopWebcam();
  }
}
