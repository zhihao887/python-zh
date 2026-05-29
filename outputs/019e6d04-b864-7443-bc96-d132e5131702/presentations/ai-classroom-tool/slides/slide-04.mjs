export async function slide04(presentation, ctx) {
  const slide = presentation.slides.add();
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-04-bg.png", x: 0, y: 0, width: 1280, height: 720, fit: "contain", alt: "slide 04 png layer 1", name: "s04-slide-04-bg" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-04-title.png", x: 0, y: 0, width: 880, height: 150, fit: "contain", alt: "slide 04 png layer 2", name: "s04-slide-04-title" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-04-kpis.png", x: 86, y: 166, width: 1110, height: 118, fit: "contain", alt: "slide 04 png layer 3", name: "s04-slide-04-kpis" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-04-table.png", x: 84, y: 312, width: 720, height: 348, fit: "contain", alt: "slide 04 png layer 4", name: "s04-slide-04-table" });
  await ctx.addImage(slide, { path: "E:/vibecoding/python-zh/python-zh/outputs/019e6d04-b864-7443-bc96-d132e5131702/presentations/ai-classroom-tool/assets/slide-04-insight.png", x: 844, y: 312, width: 360, height: 348, fit: "contain", alt: "slide 04 png layer 5", name: "s04-slide-04-insight" });
  return slide;
}
