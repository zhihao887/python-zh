export async function slide02(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-02-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 02 png layer 1", name: "s02-slide-02-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-02-title.png", x: 0, y: 0, width: 850, height: 190, fit: "contain", alt: "slide 02 png layer 2", name: "s02-slide-02-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-02-before-after.png", x: 80, y: 210, width: 1120, height: 260, fit: "contain", alt: "slide 02 png layer 3", name: "s02-slide-02-before-after" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-02-loop.png", x: 158, y: 486, width: 960, height: 190, fit: "contain", alt: "slide 02 png layer 4", name: "s02-slide-02-loop" });
  return slide;
}
