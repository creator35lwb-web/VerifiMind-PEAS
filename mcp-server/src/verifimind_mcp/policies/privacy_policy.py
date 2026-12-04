"""Canonical plain-text Privacy Policy served to JSON clients."""

from verifimind_mcp.policies.activation_notice import (
    REGISTRATION_GATE_WHEN_EN as _GATE_WHEN_EN,
    REGISTRATION_GATE_WHEN_MS as _GATE_WHEN_MS,
    TO_BE_ANNOUNCED_EN as _TBA_EN,
    TO_BE_ANNOUNCED_MS as _TBA_MS,
    _human_en,
    _human_ms,
    sentence_case as _sentence,
)

PRIVACY_POLICY_VERSION = "2.8"
# RELEASE-IDENTITY EDIT POINT: the publication day of this revision (the merge
# that deploys it). The "Published and effective" lines below render from it.
PRIVACY_POLICY_EFFECTIVE_DATE = "2026-12-03"

PRIVACY_POLICY = f"""
VerifiMind-PEAS — Privacy Policy and Personal Data Protection Notice v2.8
Published and effective: {_human_en(PRIVACY_POLICY_EFFECTIVE_DATE)} (previous: v2.7, October 15, 2026)

1. WHO WE ARE
The hosted service at verifimind.ysenseai.org is operated by Alton Lee Wei Bin
(YSenseAI, an independent project in Malaysia), who is the data controller for
that service. VerifiMind-PEAS is an open-source multi-model AI validation
framework. This notice also covers its Early Adopter (EA) and PILOT programs.

2. CURRENT SERVICE AVAILABILITY
Eight validation and built-in-template tools are currently available. Three
coordination and two custom-template mutation tools are temporarily unavailable
while owner-scoped controls and URL-fetch protections are rebuilt. No paid
services are active. Registration does not create a time-limited entitlement.
As announced in Section 3, the four execution tools will require a free
registered UUID {_GATE_WHEN_EN}.

3. DATA, SOURCES, AND YOUR CHOICES
We receive data directly from registration, feedback, and validation-tool calls,
and generate limited timestamps, identifiers, and operational records.

Registration through the /register page requires an email address and
acceptance/acknowledgement of the current Terms and Privacy Policy. A name,
feedback, feedback category, and email-update consent are optional. The
lightweight API registration (POST /register) requires only consent; an email
there is optional and used for account recovery and duplicate prevention. We
generate a pseudonymous UUID, registration timestamp, tier/cohort label, and
consent record.

ADVANCE NOTICE — {_GATE_WHEN_EN}, the four execution tools
(consult_agent_x, consult_agent_z, consult_agent_cs, run_full_trinity) will
require an authenticated session tied to a free registered account, for
hosted-key and BYOK execution alike. Until that date, the eight active
tools remain available anonymously. Registration and sign-in happen inside
the OAuth authorization flow: we verify your email with a one-time code,
and each client connection then receives its own revocable OAuth
credential; local clients may use a personal access token issued from your
account. Tool discovery, the template-read tools, and every web page remain
available without registration, and registration remains free. Your account
UUID remains a non-secret identifier and is never itself a credential; the
issued tokens are the credentials — keep them private like keys, and revoke
any of them at any time.

Using a validation tool requires concept or prompt content. Additional context,
BYOK credentials, and save_to_history are optional. Without the required
prompt the requested validation cannot run. IP addresses and request metadata are
automatically processed for rate limiting, service operation, and abuse/security
investigation. Security logs may be correlated with account or UUID activity only
when reasonably needed for those purposes or legal compliance.

We do not intentionally request or store account passwords, API keys, payment
details, precise-location profiles, or browsing profiles as registration fields.
No paid checkout is active and we never sell personal data. Do not submit
passwords, API keys, credentials, or other secrets in registration, feedback, or
validation prompts. Prompt content you submit is processed as described below.

4. PURPOSES
We process data to provide AI validation, identify registered cohorts, allocate
rate limits, operate dashboards, respond to private requests, process feedback,
send updates when separately consented to, prevent abuse, secure and maintain the
service, verify that execution-tool callers hold a registered identity once the
Section 3 requirement takes effect, and retain evidence of consent and
release/security decisions.

5. UUID METADATA AND VALIDATION HISTORY
If you voluntarily supply the user_uuid tool argument, Cloud Logging records the
UUID, tool, tier, and UTC timestamp for 30 days. A pseudonymous Firestore
validation record may also retain the UUID, validation/tool identifiers, scores,
recommendations, quality indicators, and timestamps. It does not include the
submitted concept name or description. Omitting user_uuid prevents that
UUID-linked metadata, but ordinary IP/request security logs may still be
retained.

{_sentence(_GATE_WHEN_EN)}, executing one of the four gated execution tools
requires an authenticated session, and the service then records structured
admission, completion, and run-lifecycle events — a pseudonymous derived
subject identifier (a keyed one-way code computed from your account UUID),
the tool name, run outcome and quality/failure metadata, and UTC timestamps
— in Cloud Logging for 30 days. These records never include your raw UUID,
email, tokens, or your concept or prompt content. Security and operational
logs (for example token issuance and abuse investigation) are kept
separately for the Section 6 retention periods and are not joined into
usage analytics as raw identifiers. This recording is a condition of using
the gated execution tools; the alternatives are using the ungated tools and
pages anonymously, or self-hosting the MIT-licensed code. Denied or
unverified execution attempts are recorded without any caller-supplied
identifier.

Separately, save_to_history=true on run_full_trinity (off by default) stores the
full result, including submitted concept text, in a shared, instance-local JSON
history. Raw records are not exposed through the public history resources, but
this store is not owner-scoped. It retains at most the 20 newest opt-in results;
the oldest entries are evicted whenever the store is read or written, and an
instance replacement clears the store. Because eviction also depends on instance
activity and lifetime, no fixed time-based retention period is guaranteed. Leave
save_to_history false for private or sensitive concepts.

Runtime custom-template registration and URL import are disabled. The hosted
service exposes built-in templates only and does not currently accept or retain
custom prompt templates.

6. STORAGE, RETENTION, AND CROSS-BORDER PROCESSING
Account, feedback, and UUID-validation records are stored in Google Cloud
Firestore in the United States (us-central1). Operational logs are held in Google
Cloud Logging for 30 days. EA/PILOT account records are retained for the duration
of membership plus 90 days unless deletion is requested earlier. Identifiable
feedback is reviewed for deletion or anonymisation when no longer needed and no
later than six months after the relevant follow-up closes, subject to a lawful or
documented security/legal hold. Pseudonymous UUID-validation records are included
in the scope of an account deletion request, subject to the same holds.

An accepted deletion request immediately de-identifies the principal account PII.
Remaining personal data is targeted for purge within 7 business days. A legal
obligation or documented security/legal hold may delay or limit deletion; where
permitted, we will explain that limitation to the requester. After the Section 3
requirement takes effect, an accepted deletion request also ends that UUID's
access to the execution tools; you may register again at any time.

Validation prompts and chained agent context are processed outside Malaysia when
hosted inference uses the providers in Section 7. Do not submit personal data or
confidential material unless you have authority to send it to those providers.

7. PROCESSORS AND DISCLOSURE
Google Cloud Platform hosts the service, Firestore, and operational logs and may
process account, feedback, validation-metadata, prompt, and request data needed to
provide that infrastructure.

Verification and account-recovery emails are sent through Brevo
(Sendinblue SAS, France), acting as our processor for the recipient address
and the verification message only. No other registration data is shared
with it.

Google Gemini and Groq are the active hosted AI-inference providers. The selected
provider receives the concept/prompt, optional context, and any prior agent output
needed to generate the requested analysis. Z and CS may use Gemini as a
construction-time fallback when Groq cannot be configured; in-flight provider
failover is currently disabled.

HOW THE HOSTED PROVIDERS' OWN TERMS TREAT YOUR CONTENT
On the hosted keys, Gemini runs the X stage (consult_agent_x and the X step of
run_full_trinity) and Groq runs Z and CS, with the Gemini fallback described
above. The hosted service uses Google's unpaid (free) Gemini API tier. Under
Google's terms for unpaid services, Google uses the content submitted and the
responses generated to provide, improve, and develop Google products and
services and machine-learning technologies, and human reviewers may read,
annotate, and process the inputs and outputs. Google says it disconnects this
data from our Google account, API key, and Cloud project before review; that
does not remove anything you write in the prompt itself. Google asks that
sensitive, confidential, or personal information not be submitted to its
unpaid services.

Groq's services agreement does not permit Groq to use inputs or outputs to
train or fine-tune models without the customer's explicit permission or
instruction. By default, Groq may log inference inputs and outputs
temporarily, for up to 30 days unless the law requires longer, to troubleshoot
errors that degrade platform reliability or to investigate suspected abuse.
Since December 3, 2026, Groq's Zero Data Retention setting has been on for the
Groq account the hosted service uses. With it on, Groq states that it does not
retain inputs or outputs for system reliability or abuse monitoring. Groq's
agreement still allows processing needed to provide the service or to comply
with the law.

These are the providers' own published terms (Google's Gemini API Additional
Terms of Service, effective March 23, 2026; the Groq Services Agreement, last
modified June 22, 2026, and Groq's data documentation). The providers may
change them; we do not control them. If you do not want your content handled
this way, leave it out of the prompt, or choose a provider and plan with
suitable data terms for every stage you use, including any fallback. BYOK
applies stage by stage: a stage runs on your provider account only when it
receives your own API key. In run_full_trinity, a key passed as the general
api_key covers all three stages, but a key supplied for just one stage
(x_api_key, z_api_key or cs_api_key) leaves the other two on the hosted
defaults above: hosted X uses Google's unpaid tier, and hosted Z or CS can use
it through the fallback. Naming a cloud provider without its API key leaves
that stage on the hosted default. If you self-host, the same choice applies to
the provider keys and plans you configure, including for the Gemini fallback.

USERS IN THE EUROPEAN ECONOMIC AREA, SWITZERLAND, OR THE UNITED KINGDOM
Google's terms require developers to use its paid services, under which Google
does not use prompts or responses to improve its products, when making an
application available to users in these regions. The hosted service uses
Google's unpaid tier and does not restrict access by region: requests reach it
through AI agents and clients on many platforms, and the address a request
comes from often belongs to that platform rather than to you. If you are in one
of these regions, the unpaid-tier handling described above applies to the X
stage of your hosted runs, and to Z or CS if they fall back to Gemini. To avoid
it, choose a provider and plan with suitable data terms for every stage you
use, including any fallback, as described above. The same applies if you
self-host.

If you choose BYOK, your prompt and ephemeral API key are sent to the provider you
select (Google Gemini, Groq, OpenAI, Anthropic, Cerebras, or Mistral; Ollama may run
locally). Provider processing, location, and retention are also governed by the
selected provider's terms and your provider-account settings. BYOK keys are used
for the call and are not intentionally written to application storage.

We may disclose data when required by law or to investigate and contain abuse or
security incidents. We do not sell personal data and no payment processor receives
registration data while paid checkout is inactive.

8. YOUR RIGHTS AND PRIVATE REQUEST CHANNEL
GET /early-adopters/status/{{your-uuid}} returns only a limited account-status
summary; it is not a complete personal-data access response. For a private access,
correction, deletion, consent-withdrawal, inquiry, or complaint request, email
alton@ysenseai.org (fallback: creator35lwb@gmail.com) and include your UUID plus
enough information to verify the request. Do not post personal data in a public
GitHub Discussion. General, non-personal questions may use GitHub Discussions.
A postal address for formal private correspondence is available through the same
verified email channel.

You may stop the optional user_uuid argument's analytics by omitting it, leave
save_to_history=false to avoid the shared full-result history, and withdraw
optional email-update consent. These requests are free of charge. You may
also revoke any individual OAuth grant or personal access token at any
time. {_sentence(_GATE_WHEN_EN)}, the Section 5 admission, completion, and
lifecycle records are a condition of gated-tool execution and cannot be
disabled while using those tools; the ungated tools, all pages, and
self-hosting remain available without them.

9. SECURITY AND COOKIES
We use restricted infrastructure access and data minimisation, but no hosted
service can guarantee absolute security. VerifiMind-PEAS does not use tracking
cookies.

10. CONTACT
Private privacy/data requests: alton@ysenseai.org
Fallback email: creator35lwb@gmail.com
General public discussion:
github.com/creator35lwb-web/VerifiMind-PEAS/discussions

11. CHANGES
This v2.8 notice adds the Section 7 description of how the hosted inference
providers' own terms treat submitted content, including Google's use of content
sent to its unpaid tier to improve its products and machine-learning
technologies and human review of that content, and a notice for users in the
European Economic Area, Switzerland, and the United Kingdom. Earlier versions
named Google Gemini and Groq as hosted providers but did not describe this;
v2.8 corrects that omission. It also records that Groq's Zero Data Retention
setting has been on for the hosted service's Groq account since December 3,
2026. It does not change what is processed, by whom, or where. It is effective
on publication because it describes existing processing and does not introduce
a fee, remove a user right, or shorten an entitlement.

Previous revision (v2.7, October 15, 2026):
This v2.7 notice replaces the fixed effective date of October 20, 2026 that
v2.6 announced for the registration requirement and its associated processing
in Sections 3 and 5: they will instead take effect on {_TBA_EN}, and not
before. Until then, the eight active tools remain available anonymously.
Nothing else changes in this revision. It is effective on publication because
it does not introduce a fee, remove a user right, or shorten an entitlement;
it defers a restriction. We will notify registered users of
future material adverse changes at least 14 days before they take effect. The
current notice is always available at verifimind.ysenseai.org/privacy.

12. NOTIS PERLINDUNGAN DATA PERIBADI — BAHASA MALAYSIA
Versi 2.8 — Diterbitkan dan berkuat kuasa pada {_human_ms(PRIVACY_POLICY_EFFECTIVE_DATE)}

SIAPA KAMI
Perkhidmatan di verifimind.ysenseai.org dikendalikan oleh Alton Lee Wei Bin
(YSenseAI, projek bebas di Malaysia), selaku pengawal data bagi perkhidmatan ini.
Notis ini turut meliputi program Early Adopter (EA) dan PILOT.

DATA, SUMBER DAN PILIHAN ANDA
Kami menerima data terus daripada borang pendaftaran, maklum balas dan panggilan
alat validasi, serta menjana cap masa, UUID samaran dan rekod operasi yang terhad.
Pendaftaran melalui halaman /register memerlukan alamat e-mel serta
penerimaan/pengakuan Terma dan Dasar Privasi. Nama, maklum balas dan persetujuan
menerima e-mel kemas kini adalah pilihan. Pendaftaran ringan melalui API
(POST /register) hanya memerlukan persetujuan; e-mel adalah pilihan.

NOTIS AWAL — {_GATE_WHEN_MS}, empat alat pelaksanaan
(consult_agent_x, consult_agent_z, consult_agent_cs, run_full_trinity) akan
memerlukan sesi yang disahkan yang terikat pada akaun berdaftar percuma,
bagi pelaksanaan kunci hos dan BYOK. Sehingga tarikh itu, lapan alat aktif
masih boleh digunakan secara tanpa nama. Pendaftaran dan log masuk berlaku
dalam aliran kebenaran OAuth: e-mel anda disahkan dengan kod sekali guna,
dan setiap sambungan klien menerima kelayakan OAuth sendiri yang boleh
dibatalkan; klien tempatan boleh menggunakan token akses peribadi yang
dikeluarkan daripada akaun anda. Penemuan alat, alat bacaan templat dan
semua halaman web kekal boleh diakses tanpa pendaftaran, dan pendaftaran
kekal percuma. UUID akaun anda kekal sebagai pengecam bukan rahsia dan
bukan kelayakan; token yang dikeluarkan ialah kelayakan — rahsiakannya
seperti kunci dan batalkannya pada bila-bila masa.

Penggunaan alat memerlukan kandungan konsep atau arahan. Konteks tambahan,
kelayakan BYOK dan save_to_history adalah pilihan. Alamat IP dan metadata
permintaan diproses secara automatik untuk had kadar, operasi, keselamatan dan
pencegahan penyalahgunaan. Kami tidak meminta kata laluan akaun, kunci API,
butiran pembayaran atau rahsia sebagai medan pendaftaran. Jangan masukkan rahsia
dalam arahan, pendaftaran atau maklum balas.

TUJUAN PEMPROSESAN
Data digunakan untuk menyediakan validasi AI, mengurus kohort dan had kadar,
mengendalikan papan pemuka, menjawab permintaan peribadi, memproses maklum balas,
menghantar kemas kini dengan persetujuan berasingan, mencegah penyalahgunaan,
menjaga keselamatan perkhidmatan, mengesahkan bahawa pemanggil alat pelaksanaan
mempunyai identiti berdaftar selepas keperluan itu berkuat kuasa, dan menyimpan
bukti persetujuan.

UUID DAN SEJARAH VALIDASI
Jika argumen user_uuid diberikan secara sukarela, Cloud Logging menyimpan UUID,
alat, tahap dan cap masa UTC selama 30 hari. Firestore juga boleh menyimpan
metadata validasi samaran seperti skor, cadangan, ID validasi, petunjuk kualiti
dan cap masa, tetapi bukan nama atau penerangan konsep. Tanpa UUID, metadata
berkaitan UUID tidak disimpan; log keselamatan IP/permintaan biasa masih boleh
disimpan.

{_sentence(_GATE_WHEN_MS)}, pelaksanaan empat alat berpagar memerlukan sesi yang
disahkan, dan perkhidmatan kemudian merekodkan peristiwa kemasukan,
penyiapan dan kitaran larian berstruktur — pengecam subjek samaran terbitan
(kod sehala berkunci yang dikira daripada UUID akaun anda), nama alat,
hasil larian serta metadata kualiti/kegagalan, dan cap masa UTC — dalam
Cloud Logging selama 30 hari. Rekod ini tidak pernah mengandungi UUID
mentah, e-mel, token, atau kandungan konsep/arahan anda. Log keselamatan
dan operasi disimpan berasingan dan tidak digabungkan sebagai pengecam
mentah ke dalam analitik penggunaan. Perekodan ini adalah syarat penggunaan
alat pelaksanaan berpagar; alternatifnya ialah menggunakan alat dan halaman
tanpa pagar secara tanpa nama, atau mengehos sendiri kod berlesen MIT.
Percubaan pelaksanaan yang ditolak atau tidak disahkan direkodkan tanpa
sebarang pengecam yang dibekalkan pemanggil.

save_to_history=true (lalai: false) menyimpan keputusan penuh termasuk teks
konsep dalam sejarah JSON setempat kepada instans yang dikongsi dan belum
diasingkan mengikut pemilik. Rekod mentah tidak dipaparkan melalui sumber sejarah
awam. Hanya 20 keputusan pilihan masuk yang terbaharu dikekalkan; rekod tertua
dikeluarkan apabila stor dibaca atau ditulis, dan penggantian instans mengosongkan
stor. Tiada tempoh simpanan berasaskan masa yang tetap kerana pengeluaran juga
bergantung pada aktiviti dan jangka hayat instans. Kekalkan false untuk konsep
peribadi atau sensitif.

STORAN, TEMPOH SIMPANAN DAN PEMINDAHAN RENTAS SEMPADAN
Rekod akaun, maklum balas dan metadata validasi disimpan dalam Google Cloud
Firestore di Amerika Syarikat (us-central1). Log operasi disimpan 30 hari. Rekod
EA/PILOT disimpan sepanjang keahlian tambah 90 hari kecuali pemadaman diminta
lebih awal. Maklum balas yang boleh dikenal pasti disemak untuk pemadaman atau
penyahpengenalan selewat-lewatnya enam bulan selepas tindakan susulan tamat,
tertakluk kepada undang-undang atau penahanan keselamatan/undang-undang yang
didokumenkan.

Apabila permintaan pemadaman diterima, maklumat peribadi utama akaun dinyahkenal
pasti dengan segera dan baki data peribadi disasarkan untuk dipadam dalam 7 hari
bekerja. Kewajipan undang-undang atau penahanan yang didokumenkan boleh mengehadkan
atau melambatkan pemadaman. Selepas keperluan pendaftaran berkuat kuasa,
permintaan pemadaman yang diterima turut menamatkan akses UUID itu kepada alat
pelaksanaan; anda boleh mendaftar semula pada bila-bila masa.

PEMPROSES DAN PENZAHIRAN
Google Cloud Platform menyediakan hos, Firestore dan log. Google Gemini dan Groq
ialah penyedia inferens AI hos yang aktif; penyedia terpilih menerima arahan,
konsep, konteks pilihan dan output ejen terdahulu yang diperlukan. Z dan CS boleh
menggunakan Gemini sebagai sandaran semasa pembinaan jika Groq tidak dapat
dikonfigurasi; pertukaran penyedia semasa permintaan sedang berjalan tidak aktif.

CARA TERMA PENYEDIA HOS MENGENDALIKAN KANDUNGAN ANDA
Dengan kunci hos, Gemini menjalankan ejen X (consult_agent_x dan langkah X dalam
run_full_trinity) dan Groq menjalankan Z serta CS, dengan sandaran Gemini yang
diterangkan di atas. Perkhidmatan hos menggunakan tahap tanpa bayaran (percuma)
API Gemini Google. Di bawah terma Google bagi perkhidmatan tanpa bayaran, Google
menggunakan kandungan yang dihantar dan respons yang dijana untuk menyediakan,
menambah baik dan membangunkan produk, perkhidmatan dan teknologi pembelajaran
mesin Google, dan pengulas manusia boleh membaca, menganotasi dan memproses
input serta output tersebut. Google menyatakan bahawa ia memutuskan kaitan data
ini dengan akaun Google, kunci API dan projek Cloud kami sebelum disemak; ini
tidak membuang apa-apa yang anda tulis dalam arahan itu sendiri. Google meminta
agar maklumat sensitif, sulit atau peribadi tidak dihantar kepada perkhidmatan
tanpa bayarannya.

Perjanjian perkhidmatan Groq tidak membenarkan Groq menggunakan input atau
output untuk melatih atau menala halus model tanpa kebenaran atau arahan jelas
pelanggan. Secara lalai, Groq boleh merekodkan input dan output inferens buat
sementara waktu, sehingga 30 hari melainkan undang-undang memerlukan tempoh
lebih lama, untuk menyelesaikan ralat yang menjejaskan kebolehpercayaan platform
atau untuk menyiasat syak penyalahgunaan. Sejak 3 Disember 2026, tetapan
Pengekalan Data Sifar (Zero Data Retention) Groq telah diaktifkan bagi akaun
Groq yang digunakan oleh perkhidmatan hos. Dengan tetapan ini, Groq menyatakan
bahawa ia tidak menyimpan input atau output untuk pemantauan kebolehpercayaan
sistem atau penyalahgunaan. Perjanjian Groq masih membenarkan pemprosesan yang
perlu untuk menyediakan perkhidmatan atau untuk mematuhi undang-undang.

Ini ialah terma yang diterbitkan oleh penyedia sendiri (Terma Perkhidmatan
Tambahan API Gemini Google, berkuat kuasa 23 Mac 2026; Perjanjian Perkhidmatan
Groq, dikemas kini 22 Jun 2026, dan dokumentasi data Groq). Penyedia boleh
mengubahnya; kami tidak mengawalnya. Jika anda tidak mahu kandungan anda
dikendalikan sedemikian, jangan masukkannya dalam arahan, atau pilih penyedia
dan pelan dengan terma data yang sesuai bagi setiap ejen yang anda gunakan,
termasuk sebarang sandaran. BYOK terpakai mengikut ejen: sesuatu ejen hanya
berjalan pada akaun penyedia anda apabila ia menerima kunci API anda sendiri.
Dalam run_full_trinity, kunci yang dihantar sebagai api_key umum meliputi
ketiga-tiga ejen, tetapi kunci untuk satu ejen sahaja (x_api_key, z_api_key
atau cs_api_key) membiarkan dua ejen lain pada tetapan lalai hos di atas: ejen
X hos menggunakan tahap tanpa bayaran Google, dan ejen Z atau CS hos boleh
menggunakannya melalui sandaran. Menamakan penyedia awan tanpa kunci API-nya
membiarkan ejen itu pada tetapan lalai hos. Jika anda mengehos sendiri,
pilihan yang sama terpakai pada kunci dan pelan penyedia yang anda
konfigurasikan, termasuk bagi sandaran Gemini.

PENGGUNA DI KAWASAN EKONOMI EROPAH (EEA), SWITZERLAND ATAU UNITED KINGDOM
Terma Google mewajibkan pembangun menggunakan perkhidmatan berbayarnya apabila
menyediakan aplikasi kepada pengguna di rantau ini; di bawah perkhidmatan
berbayar, Google tidak menggunakan arahan atau respons untuk menambah baik
produknya. Perkhidmatan hos menggunakan tahap tanpa bayaran Google dan tidak
menyekat akses mengikut rantau: permintaan sampai melalui ejen AI dan klien di
pelbagai platform, dan alamat asal sesuatu permintaan selalunya milik platform
tersebut, bukan anda. Jika anda berada di salah satu rantau ini, pengendalian
tahap tanpa bayaran di atas terpakai pada ejen X dalam larian hos anda, dan
pada Z atau CS jika ia menggunakan sandaran Gemini. Untuk mengelakkannya, pilih
penyedia dan pelan dengan terma data yang sesuai bagi setiap ejen yang anda
gunakan, termasuk sebarang sandaran, seperti yang diterangkan di atas. Perkara
yang sama terpakai jika anda mengehos sendiri.

Jika anda memilih BYOK, arahan dan kunci API sementara dihantar kepada penyedia
pilihan anda (Google Gemini, Groq, OpenAI, Anthropic, Cerebras atau Mistral;
Ollama boleh berjalan secara tempatan). Pemprosesan, lokasi dan tempoh simpanan
penyedia turut tertakluk kepada terma penyedia dan tetapan akaun anda. Data juga
boleh dizahirkan apabila diwajibkan undang-undang atau untuk menyiasat insiden
keselamatan. Data peribadi tidak dijual.

HAK DAN SALURAN PERMINTAAN PERIBADI
GET /early-adopters/status/{{uuid}} hanya memberikan ringkasan status dan bukan
jawapan akses data yang lengkap. Untuk akses, pembetulan, pemadaman, penarikan
persetujuan, pertanyaan atau aduan secara peribadi, e-mel alton@ysenseai.org
(sandaran: creator35lwb@gmail.com) dengan UUID dan maklumat yang mencukupi untuk
pengesahan. Jangan siarkan data peribadi dalam GitHub Discussion awam. Alamat pos
untuk surat-menyurat rasmi boleh diperoleh melalui saluran e-mel yang disahkan.
Anda boleh menghentikan analitik argumen user_uuid dengan tidak memberikannya,
mengekalkan save_to_history=false, menarik persetujuan e-mel pilihan, dan
membatalkan mana-mana geran OAuth atau token akses peribadi pada bila-bila
masa. {_sentence(_GATE_WHEN_MS)}, rekod kemasukan, penyiapan dan kitaran larian
adalah syarat pelaksanaan alat berpagar dan tidak boleh dimatikan semasa
menggunakan alat tersebut; alat tanpa pagar, semua halaman dan pengehosan
sendiri kekal tersedia tanpanya. E-mel pengesahan dan pemulihan dihantar
melalui Brevo (Sendinblue SAS, Perancis) sebagai pemproses bagi alamat
penerima dan mesej pengesahan sahaja.

KESELAMATAN, KUKI DAN PERUBAHAN
Kami menggunakan akses infrastruktur terhad dan peminimuman data, tetapi tiada
perkhidmatan hos dapat menjamin keselamatan mutlak. Kami tidak menggunakan kuki
penjejakan.

Versi 2.8 menambah penerangan tentang cara terma penyedia inferens hos sendiri
mengendalikan kandungan yang dihantar, termasuk penggunaan kandungan yang
dihantar kepada tahap tanpa bayaran Google untuk menambah baik produk dan
teknologi pembelajaran mesinnya serta semakan manusia ke atas kandungan itu, dan
notis bagi pengguna di EEA, Switzerland dan United Kingdom. Versi terdahulu
menamakan Google Gemini dan Groq sebagai penyedia hos tetapi tidak menerangkan
perkara ini; v2.8 membetulkan ketinggalan itu. Ia juga merekodkan bahawa
tetapan Pengekalan Data Sifar Groq telah diaktifkan bagi akaun Groq perkhidmatan
hos sejak 3 Disember 2026. Ia tidak mengubah apa yang diproses, oleh siapa atau
di mana. Ia berkuat kuasa semasa diterbitkan kerana ia menerangkan pemprosesan
sedia ada dan tidak memperkenalkan yuran, menghapuskan hak pengguna atau
memendekkan kelayakan.

Semakan terdahulu (v2.7, 15 Oktober 2026):
Versi 2.7 menggantikan tarikh kuat kuasa tetap 20 Oktober 2026 yang
diumumkan oleh v2.6 bagi keperluan pendaftaran dan pemprosesan berkaitannya: ia
akan berkuat kuasa pada {_TBA_MS}, dan tidak sebelum itu. Sehingga itu, lapan
alat aktif masih boleh digunakan secara tanpa nama. Tiada perubahan lain dalam
versi ini; ia berkuat kuasa semasa diterbitkan kerana tidak memperkenalkan
yuran, menghapuskan hak pengguna atau memendekkan kelayakan. Pengguna berdaftar
akan dimaklumkan sekurang-kurangnya 14 hari sebelum perubahan material yang
memudaratkan pada masa hadapan berkuat kuasa.
"""
