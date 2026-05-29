export async function slide08(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-08-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 08 png layer 1", name: "s08-slide-08-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-08-title.png", x: 0, y: 0, width: 900, height: 150, fit: "contain", alt: "slide 08 png layer 2", name: "s08-slide-08-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-08-chain.png", x: 80, y: 170, width: 1120, height: 250, fit: "contain", alt: "slide 08 png layer 3", name: "s08-slide-08-chain" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-08-outcomes.png", x: 104, y: 438, width: 1080, height: 170, fit: "contain", alt: "slide 08 png layer 4", name: "s08-slide-08-outcomes" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-08-close.png", x: 260, y: 640, width: 760, height: 60, fit: "contain", alt: "slide 08 png layer 5", name: "s08-slide-08-close" });
  return slide;
}
