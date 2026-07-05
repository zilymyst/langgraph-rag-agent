import OpenAI from "openai";
import "dotenv/config";

const client = new OpenAI({
  apiKey: process.env.MIDSCENE_MODEL_API_KEY,
  baseURL: process.env.MIDSCENE_MODEL_BASE_URL,
});

async function main() {
  const resp = await client.chat.completions.create({
    model: process.env.MIDSCENE_MODEL_NAME,
    messages: [
      {
        role: "user",
        content: [
          {
            type: "text",
            text: "图片里是什么动物？"
          },
          {
            type: "image_url",
            image_url: {
              url: "https://upload.wikimedia.org/wikipedia/commons/3/3a/Cat03.jpg"
            }
          }
        ]
      }
    ]
  });

  console.log(resp.choices[0].message.content);
}

main().catch((e) => {
    console.log("====================");
    console.log(e);

    if (e.response) {
        console.log("RESPONSE:");
        console.log(e.response);
    }

    if (e.error) {
        console.log("ERROR:");
        console.log(e.error);
    }

    if (e.message) {
        console.log("MESSAGE:");
        console.log(e.message);
    }

    if (e.cause) {
        console.log("CAUSE:");
        console.log(e.cause);
    }
});