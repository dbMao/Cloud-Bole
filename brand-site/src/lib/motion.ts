export const motionTokens = {
  hero: {
    scrub: 0.6,
    scaleTo: 0.96,
    blurTo: 6,
    fadeTo: 0.86
  },
  scene: {
    copyFade: 0.86,
    visualScale: 0.972,
    blurTo: 4
  },
  workflow: {
    endMultiplier: 4.8,
    scrub: 0.55,
    snapSteps: 5
  }
};

export function canUsePinnedStorytelling(width: number, reducedMotion: boolean) {
  return width >= 1180 && !reducedMotion;
}
