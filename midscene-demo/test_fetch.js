import "dotenv/config";

console.log(process.env.MIDSCENE_MODEL_API_KEY);
console.log("KEY:", process.env.MIDSCENE_MODEL_API_KEY?.slice(0, 8));
console.log("BASE:", process.env.MIDSCENE_MODEL_BASE_URL);
console.log("MODEL:", process.env.MIDSCENE_MODEL_NAME);
console.log("FAMILY:", process.env.MIDSCENE_MODEL_FAMILY);

const options = {
  method: "POST",
  headers: {
    Authorization: `Bearer ${process.env.MIDSCENE_MODEL_API_KEY}`,
    "Content-Type": "application/json"
  },
  body: JSON.stringify({
    model: "Qwen/Qwen3-VL-30B-A3B-Instruct",
    messages: [
      {
        role: "user",
        content: [
          {
            type: "image_url",
            image_url: {
              url: "https://sf-maas.s3.us-east-1.amazonaws.com/images/recu6XGt8qdl2E.png"
            }
          },
          {
            type: "text",
            text: "What's this?"
          }
        ]
      }
    ]
  })
};

fetch("https://api.siliconflow.com/v1/chat/completions", options)
  .then(async (res) => {
    console.log("Status:", res.status);
    const text = await res.text();
    console.log(text);
  })
  .catch(console.error);