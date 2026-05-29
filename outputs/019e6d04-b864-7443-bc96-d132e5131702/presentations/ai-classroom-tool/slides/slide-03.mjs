export async function slide03(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-03-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 03 png layer 1", name: "s03-slide-03-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-03-title.png", x: 0, y: 0, width: 780, height: 150, fit: "contain", alt: "slide 03 png layer 2", name: "s03-slide-03-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-03-console.png", x: 100, y: 176, width: 1080, height: 444, fit: "contain", alt: "slide 03 png layer 3", name: "s03-slide-03-console" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-03-note.png", x: 240, y: 646, width: 800, height: 62, fit: "contain", alt: "slide 03 png layer 4", name: "s03-slide-03-note" });
  return slide;
}
