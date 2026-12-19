# The Future in Tech

![The builder validates local audio and YAML before generating RSS with public media URLs.](docs/overview.svg)

## Build the audio feed

Use Python 3.10 or newer from this directory. Replace the example URL with the
public directory where you plan to host `feed.xml`, `audio/` and `images/`.
The commands run locally and upload nothing.

```sh
python -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python build_feed.py --base-url https://example.org/podcast/ --check
python build_feed.py --base-url https://example.org/podcast/
python -m unittest -v
```

The first build command validates the feed in memory. The second writes or
replaces `feed.xml` in the current directory. Use `--output show.xml` to change
the filename or `--source path/to/feed.yaml` to read a different podcast.
Keep the media URLs stable after publishing because they identify episodes in RSS.

To add an episode, put its audio in `audio/` and copy an existing entry in
`feed.yaml`. Give it a unique file path, the exact file length in bytes,
a quoted duration such as `"00:04:18"` and a publication date including the time
zone. Paths such as `/audio/TFIT01.mp3` are relative to the YAML directory and
the full base URL, including any subdirectory. The builder checks metadata,
file presence and byte counts. It does not decode or measure the audio.

## About the show

<img src="images/artwork.jpg" alt="The Future in Tech cover artwork" width="250">

The [Future in Tech](https://go.raybo.org/tfit) is a weekly series powered by [LinkedIn Learning](https://www.linkedin.com/learning/) hosted by Senior Staff Instructor [Ray Villalobos](https://www.linkedin.com/in/planetoftheweb).

You can [watch it on LinkedIn](https://go.raybo.org/tfit-episodes) every Thursday at 2pm ET, 11am PT. The goal of this series is to spark conversations, provide practical tips and resources to help developers work, learn, and tackle challenges related to working in the technology industry.

We're talking about Generative AI tools like ChatGPT, Dall-E*2, Hugging Face by talking to some of the leaders delivering the tools, strategies and technologies that make working in technology exciting. We'll discuss how they broke into technology, business strategies, ethical concerns and technical skills.

You have a chance to hear from people who are not just talking about, but building the next generation tools like Open AI and leaders who've worked for and with Fortune 500 companies like Microsoft, Google, LinkedIn,  IBM,  Open AI and more.

---
## More Info
- [The Future in Tech Page](https://go.raybo.org/tfit)
- [Episode Guide](https://go.raybo.org/tfit-episodes)
- [YouTube Playlist](https://go.raybo.org/tfit-youtube)
- [Podcast Feed - Audio Only](https://go.raybo.org/tfit-feed-audio)
- [Episode Newsletter](https://go.raybo.org/tfit-newsletter)
