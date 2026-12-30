// TUDO que liga o site às redes fica aqui. Trocou um link? Mude só neste arquivo: site, página de links e rodapé mudam juntos.
window.VR = {
  whatsapp: "5534920043717",            // agência: contato para shows
  telefone: "(34) 92004-3717",
  agencia: { nome: "Repete Music", site: "https://www.instagram.com/repetemusicoficial/" },     // nome da agência como deve aparecer no crédito do rodapé
  mensagem: "Olá! Vim pelo site do Valtene Ricardo e quero falar sobre um show.",
  redes: [
    { nome: "YouTube",   user: "@valtenericardooficial",     url: "https://www.youtube.com/@valtenericardooficial", chamada: "Clipes oficiais" },
    { nome: "Instagram", user: "@valtenericardooficial", url: "https://www.instagram.com/valtenericardooficial/", chamada: "Fotos e bastidores" },
    { nome: "TikTok",    user: "@valtene54",                 url: "https://www.tiktok.com/@valtene54", chamada: "Vídeos curtos" }
  ],
  plataformas: [
    { nome: "Spotify",     url: "https://open.spotify.com/artist/3lbS6TDWxK8Snp5mGl3T7S" },
    { nome: "Apple Music", url: "https://music.apple.com/br/artist/valtene-ricardo/1671317072" },
    { nome: "Deezer",      url: "https://www.deezer.com/artist/201305947" }
  ],
  agendaAberta: 2027,   // ano com datas abertas (0 esconde os meses)
  // Shows marcados aparecem acima dos meses. Exemplo de linha:
  // { data: "2027-01-31", cidade: "Cidade / MG", local: "Nome do evento", link: "" },
  shows: [],
  // Músicas que tocam no site, nesta ordem. A primeira abre o site. Os mp3 ficam em som/.
  tocador: { volume: 0.6, musicas: [
    { nome: "Mil Quilômetros", arquivo: "som/mil-quilometros.mp3" },
    { nome: "Não Aprendi Te Esquecer", arquivo: "som/nao-aprendi-te-esquecer.mp3" },
    { nome: "Treze Horas", arquivo: "som/treze-horas.mp3" }
  ] },
  // A primeira música da lista é o destaque do site. "clipe: true" = clipe oficial.
  musicas: [
    { id: "mil-quilometros", nome: "Mil Quilômetros", ano: 2025, video: "NMzOi-JAso8", clipe: true, img: "fotos/clipe-mil-quilometros.jpg" },
    { id: "nao-aprendi-te-esquecer", nome: "Não Aprendi Te Esquecer", ano: 2024, video: "EOYb3vOqHwY", clipe: true, img: "fotos/clipe-nao-aprendi-te-esquecer.jpg" },
    { id: "treze-horas", nome: "Treze Horas", ano: 2023, video: "hmF74Rdtkew", clipe: true, img: "fotos/clipe-treze-horas.jpg", capa: "fotos/disco-treze-horas.jpg",
      apple: "https://music.apple.com/br/album/treze-horas/1710589718?i=1710589720", deezer: "https://www.deezer.com/album/497513991" },
    { id: "nao-vou-vacilar", nome: "Não Vou Vacilar", ano: 2023, video: "D6NP590390I", capa: "fotos/disco-nao-vou-vacilar.jpg",
      apple: "https://music.apple.com/br/album/n%C3%A3o-vou-vacilar/1671317071?i=1671317074", deezer: "https://www.deezer.com/album/406546167" }
  ]
};
