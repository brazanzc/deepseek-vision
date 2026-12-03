export const config = {
  api: { bodyParser: false },
};

export default async function handler(req, res) {
  if (req.method === "GET") {
    return res.status(200).json({ ok: true, mensaje: "API activa" });
  }
  if (req.method !== "POST") {
    return res.status(405).json({ respuesta: "Método no permitido" });
  }

  const apiKey = process.env.DEEPSEEK_API_KEY;
  if (!apiKey) {
    return res.status(500).json({ respuesta: "Falta DEEPSEEK_API_KEY en Vercel." });
  }

  try {
    // Lee el cuerpo multipart nativo usando Web Request + formData()
    const protocol = req.headers["x-forwarded-proto"] || "https";
    const url = `${protocol}://${req.headers.host}${req.url}`;
    const webReq = new Request(url, {
      method: "POST",
      headers: req.headers,
      body: req,
      duplex: "half",
    });

    const formData = await webReq.formData();
    const texto = (formData.get("texto") || "").toString().trim();
    const imagen = formData.get("imagen");

    if (!texto && !imagen) {
      return res.status(400).json({ respuesta: "Envía al menos una imagen o un texto." });
    }

    const contenido = [
      { type: "text", text: texto || "Resume o responde lo principal de esta imagen." }
    ];

    if (imagen && typeof imagen.arrayBuffer === "function") {
      const buffer = Buffer.from(await imagen.arrayBuffer());
      const b64 = buffer.toString("base64");
      contenido.push({
        type: "image_url",
        image_url: { url: `data:image/jpeg;base64,${b64}`, detail: "auto" }
      });
    }

    const dsRes = await fetch("https://api.deepseek.com/chat/completions", {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        "Authorization": `Bearer ${apiKey}`
      },
      body: JSON.stringify({
        model: "deepseek-flash",
        messages: [
          { role: "system", content: "Responde en español de forma muy corta y directa." },
          { role: "user", content: contenido }
        ],
        max_tokens: 200
      })
    });

    const data = await dsRes.json();
    if (!dsRes.ok) {
      return res.status(500).json({ respuesta: `Error DeepSeek (${dsRes.status}): ${JSON.stringify(data)}` });
    }

    return res.status(200).json({ respuesta: data.choices[0].message.content });
  } catch (err) {
    return res.status(500).json({ respuesta: `Error servidor: ${err.message}` });
  }
}