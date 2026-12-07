export default {
  name: 'inicio', type: 'document', title: 'Página de inicio',
  fields: [
    // ── Portada ──
    {name:'tituloPortada', type:'string', title:'Titular de la portada (primera parte)',
     description:'Lo primero y más grande que se lee al entrar. Ejemplo: "Marquillas, clisés y apliques". Máximo 60 letras.',
     validation: r => r.max(60)},
    {name:'tituloDestacado', type:'string', title:'Titular de la portada (parte en color)',
     description:'Sigue al titular y sale en cursiva y color. Ejemplo: "con el sello de tu marca."',
     validation: r => r.max(50)},
    {name:'textoPortada', type:'text', rows:3, title:'Texto debajo del titular',
     description:'Dos o tres frases: quiénes son y por qué escribirles hoy.',
     validation: r => r.max(300)},

    // ── Quiénes somos ──
    {name:'quienesTitulo', type:'string', title:'Quiénes somos: título',
     description:'Ejemplo: "Una fábrica que convierte tu marca en objeto."', validation: r => r.max(80)},
    {name:'quienesTexto', type:'text', rows:3, title:'Quiénes somos: texto',
     description:'Dos frases sobre la empresa.', validation: r => r.max(300)},
    {name:'historia', type:'array', title:'Nuestra historia (los pasos)',
     description:'Los momentos de la empresa, del más antiguo al más reciente. Se recomiendan tres.',
     of:[{type:'object', fields:[
       {name:'titulo', type:'string', title:'Título del momento', description:'Ejemplo: "Empezamos con el fotograbado"'},
       {name:'texto', type:'text', rows:2, title:'Qué pasó'}
     ], preview:{select:{title:'titulo', subtitle:'texto'}}}],
     validation: r => r.max(6)},

    // ── Misión, visión, valores ──
    {name:'mision', type:'text', rows:3, title:'Misión', description:'Qué hacen y para quién.', validation: r => r.max(400)},
    {name:'vision', type:'text', rows:3, title:'Visión', description:'Dónde quieren estar.', validation: r => r.max(400)},
    {name:'valores', type:'text', rows:3, title:'Valores', description:'Lo que no negocian.', validation: r => r.max(400)},

    // ── Campos de la versión anterior del sitio: ya no se usan, quedan ocultos ──
    {name:'titular', type:'string', title:'(antiguo) Titular', hidden:true},
    {name:'subtitulo', type:'text', title:'(antiguo) Subtítulo', hidden:true},
    {name:'cifras', type:'array', title:'(antiguo) Cifras', hidden:true,
     of:[{type:'object', fields:[{name:'numero', type:'string'},{name:'texto', type:'string'}]}]},
  ],
  preview: {prepare: () => ({title: 'Página de inicio', subtitle: 'Titular, quiénes somos, historia, misión y visión'})}
}
