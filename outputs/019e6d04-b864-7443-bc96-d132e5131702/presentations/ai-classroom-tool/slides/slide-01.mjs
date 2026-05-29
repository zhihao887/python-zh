export async function slide01(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-01-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 01 png layer 1", name: "s01-slide-01-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-01-title.png", x: 74, y: 76, width: 570, height: 300, fit: "contain", alt: "slide 01 png layer 2", name: "s01-slide-01-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-01-hero.png", x: 690, y: 128, width: 520, height: 430, fit: "contain", alt: "slide 01 png layer 3", name: "s01-slide-01-hero" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-01-loop.png", x: 126, y: 586, width: 1030, height: 88, fit: "contain", alt: "slide 01 png layer 4", name: "s01-slide-01-loop" });
  return slide;
}
