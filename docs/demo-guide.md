# MailPeek demo

Use the [interactive browser demo](https://itspsr.github.io/mailpeek/) to create a sample email, generate example HTML, simulate opens and clicks, search, filter events, and download CSV. Each browser stores its own sample data.

## Run the actual tracking flow

Follow [Quick start](../README.md#quick-start) to start MailPeek. Use a local instance and synthetic recipient addresses such as `reader@example.org`. Run `mailpeek seed-demo`, or use the Docker Compose seed command in the quick start.

1. Sign in at `http://localhost:8000`.
2. Fill in **Label**, **Recipient**, and **Subject**, then select **Create pixel** and **View email**.
3. Copy the image URL from the HTML. In the terminal, paste it at the prompt below. The wait accounts for the preview suppression window.

   ```sh
   read -r -p 'Paste the pixel URL: ' pixel_url
   sleep 11
   curl --fail --silent --show-error --dump-header - --output /dev/null "$pixel_url"
   ```

4. Refresh the detail page. The timeline should show an **Open** event and the pixel response should be `200` with an image content type.
5. Create a tracked link with `https://example.org/` as the destination, then use the new tracking URL below. The response should be a `302` with the example URL as its destination.

   ```sh
   read -r -p 'Paste the tracked link: ' tracked_url
   curl --silent --show-error --dump-header - --output /dev/null "$tracked_url"
   ```

6. Refresh the page and choose **Clicks** in the timeline filter. Select **Export CSV** to inspect both events.

Open events record image requests. A mail app or proxy can fetch the image before a recipient reads the message. Real remote email tracking needs a publicly reachable HTTPS instance.
