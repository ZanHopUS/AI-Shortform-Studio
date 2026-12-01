/* Seek-safe GSAP helpers, independent of any render engine implementation. */
window.StudioMotion = {
  timeline(id, variant, scale, duration, groups) {
    const tl = gsap.timeline({paused: true});
    tl.fromTo(`#${id}-title-inner`, {y: 34 * scale, opacity: 0},
      {y: 0, opacity: 1, duration: .35, ease: 'power2.out'}, 0);
    tl.fromTo(`#${id}-panel-inner`, {scale: .93, opacity: 0},
      {scale: 1, opacity: 1, duration: .35, ease: 'power2.out'}, .12);
    if (variant === 'request' || variant === 'response') {
      tl.fromTo(`#${id}-packet`, {x: 0}, {x: 430 * scale, duration: 1.65, ease: 'power1.inOut'}, .55);
    } else {
      tl.fromTo(`#${id}-accent`, {scaleX: .08}, {scaleX: 1, duration: 2.7, ease: 'power1.out'}, .4);
    }
    groups.forEach((g, i) => {
      tl.fromTo(`#${id}-caption-text-${i}`, {y: 16 * scale, opacity: 0},
        {y: 0, opacity: 1, duration: .12, ease: 'power1.out'}, g.start);
      tl.to(`#${id}-caption-text-${i}`, {opacity: 0, duration: .1}, Math.max(g.start + .13, g.end - .1));
    });
    return tl;
  }
};
