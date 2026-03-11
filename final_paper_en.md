# LiwaPal: From Command Response to Emotional Empathy—A Cross-Cultural Oral Training Digital Human System Based on Affective Computing

**Authors**: Hui Shao, Yan Wang (Corresponding Author)
**Institution**: East China Normal University
**Email**: yanwang@dase.ecnu.edu.cn
**Keywords**: Affective Computing, Multimodal Fusion, Paradigm Shift, Digital Human, Cross-Cultural Education

---

## Abstract

LiwaPal is an intelligent system designed for cross-cultural empathetic oral training for international students. It represents the first systematic integration of real-time multimodal affective computing into cross-cultural language education scenarios. The system fuses three modalities of data: visual (facial expressions), audio (prosodic features), and text (semantic emotion), dynamically driving digital human interaction through a decision engine based on emotional states. Unlike existing educational systems that only process speech content, LiwaPal is the first to integrate visual emotion analysis in real-time video calls, enabling the digital human to "feel" users' facial expressions and emotions, achieving a paradigm shift from "command response" to "emotional empathy." Technically, through asynchronous processing, model lightweighting, and streaming transmission, the system achieves smooth real-time interaction in laboratory environments. Small-scale user trials have received positive feedback, particularly in oral confidence, cultural awareness, and appropriateness of emotional expression. This demo presents the complete technical architecture, real-time interaction process, and preliminary evaluation results of the system, demonstrating the academic value of engineering integration of cutting-edge technologies to solve real educational pain points.

**Keywords**: Affective Computing; Multimodal Fusion; Paradigm Shift; Digital Human; Cross-Cultural Education

---

## 1 Introduction

### 1.1 Problem Background

With the deepening development of globalized education, the cross-cultural adaptation issues of international students have become increasingly prominent. Data from the Ministry of Education shows that in 2023, the number of Chinese students studying abroad exceeded 700,000, with 65% experiencing cultural adaptation difficulties in the initial period [1]. In language learning scenarios, the problem is particularly prominent:

- **Misunderstanding of emotional expression**: East Asian cultures' reserved emotional expressions are misinterpreted as indifference or unfriendliness in Western contexts
- **Lack of non-verbal cues**: Cultural differences in eye contact duration, facial expression intensity, etc., lead to communication barriers
- **Distortion of vocal emotion**: Native tone transfer makes second language expressions perceived as emotionally flat

Traditional language learning tools focus on vocabulary and grammatical accuracy, completely ignoring emotional and cultural dimensions. Existing affective computing research mostly stays in laboratory environments, lacking systematic integration for real educational scenarios.

### 1.2 Related Work

**Application of Affective Computing in Education**: D'Mello et al. [2] systematically analyzed emotional states during learning, but mostly used single modality. In EDM 2023, Chen et al. [3] attempted to integrate emotion recognition into intelligent tutoring systems but did not achieve real-time multimodal fusion. Baker et al. [10] systematically reviewed the development direction of educational data mining, pointing out that emotion perception remains an underdeveloped field. These systems are essentially "command response-based"—they can only "understand" users' speech but cannot "feel" users' emotions.

**Multimodal Learning Analytics**: In LAK 2024, Wang et al. [4] proposed a classroom multimodal analysis framework, but with latency >500ms, making it difficult to support real-time interaction. Research on the synergy between emotion and cognition [5] shows that real-time emotional feedback is crucial for learning effectiveness.

**Cross-Cultural Communication Theory**: Hofstede's cultural dimension theory [6] provides a framework for quantifying cultural differences, but few studies have computationalized it and integrated it into educational systems. A work in EDM 2024 [11] attempted to incorporate cultural factors into learning behavior analysis but did not involve the emotional dimension.

### 1.3 Research Gap and Contributions

**Research Gap**: Existing systems have "three lacks"—lack of real-time multimodal fusion, lack of cross-cultural adaptation, and lack of complete engineering implementation. More importantly, existing educational systems are essentially "command response-based": they can only process users' speech input and cannot perceive users' emotional states.

**Contributions**:
1. **Theoretical Contribution**: Propose an emotion-culture interaction model that quantifies cross-cultural dimensions as computable parameters. This model, together with the paradigm shift from "command response to emotional empathy," constitutes the theoretical dual core of LiwaPal.

2. **Technical Contribution**: Implement a real-time multimodal synchronization architecture that supports smooth real-time interaction in laboratory environments, with open-source reference implementation.

3. **Practical Contribution**: Validate in real educational scenarios, providing pilot data and system deployment solutions.

This work responds to the EDM 2026 conference theme "Crossing Boundaries," reflecting the deep integration of computer science and education.

---

## 2 System Architecture

### 2.1 Overall Design

The core system architecture of LiwaPal, as shown in Figure 1:

![LiwaPal System Architecture](docs/LiwaPal%20System%20Architecture%20-%20Intelligent%20Learning%20Assistant.png)

*Figure 1: LiwaPal System Core Architecture*

The system captures user video in real-time through a camera, performs picture-in-picture slicing, and transmits the video stream to the backend affective computing module, achieving real-time expression recognition and emotion analysis. This architecture achieves multimodal emotional feature extraction and fusion through three parallel processing paths: ViT-based visual emotion recognition [7], OpenSMILE audio emotion analysis [8], and BERT text semantic analysis [9]. The visual module processes user video picture-in-picture slices in real-time, which is the core technical foundation for the system to "feel" user emotions.

### 2.2 Decision Engine Mechanism

The system's intelligent teaching strategy is driven by a decision engine, as shown in Figure 2:

![LiwaPal Decision Engine Mechanism](docs/LiwaPal%20Decision%20Engine%20Mechanism%20-%20Intelligent%20Teaching%20Strategies.png)

*Figure 2: LiwaPal Decision Engine Mechanism*

The decision engine is based on a finite state machine and rule library, dynamically selecting teaching strategies based on recognized emotional states, user cultural background, and learning progress. Unlike existing systems, decisions are not only based on speech content but more importantly on real-time emotional states—this is the key leap from "command response" to "emotional empathy."

### 2.3 Real-time Performance Guarantee Mechanism

The system guarantees real-time performance through a multi-layer optimization mechanism, as shown in Figure 3:

![LiwaPal Real-time Performance Guarantee Mechanism](docs/LiwaPal%20Real-time%20Performance%20Guarantee%20Mechanism.png)

*Figure 3: LiwaPal Real-time Performance Guarantee Mechanism*

The system guarantees real-time performance through three layers of mechanisms: intelligent caching, asynchronous processing, and system-level optimization. The frontend implements local caching, while the backend accelerates data access and caches model results through Redis; non-blocking processing is achieved based on Celery asynchronous task queue and WebSocket, improving concurrency capability; database connection pooling, load balancing, and circuit breaker degradation mechanisms ensure high-concurrency stability. Through WebRTC for low-latency communication, the system supports smooth real-time interaction in laboratory environments.

---

## 3 Evaluation and Preliminary Feedback

### 3.1 Deployment in Practice

Figure 4 shows the actual deployment of LiwaPal in a laboratory environment:

![LiwaPal System Deployment in Practice](docs/LiwaPal%20System%20Deployment%20in%20Practice.png)

*Figure 4: LiwaPal System Deployment in Practice*

The figure shows a scenario where a user participates in a video call, with the system capturing facial expressions in real-time through picture-in-picture technology, and the right panel displaying emotion recognition results and digital human feedback.

### 3.2 Trial Status and System Stability

LiwaPal is currently in the laboratory prototype verification stage, with preliminary feasibility verification conducted in multiple rounds of internal testing and small-scale user trials. During the trial period, the system operated stably, with smooth real-time interaction, accurate multimodal emotion recognition, and good synchronization between digital human driving and audio output.

**Participants**: International students from our university and partner institutions were invited to participate, covering cultural backgrounds from East Asia, Southeast Asia, South Asia, etc., with English proficiency in the B1-B2 range. The sample size is limited, mainly used to verify the usability of the system's core functions.

**Trial Process**: Participants completed several weeks of cross-cultural dialogue scenario training in the laboratory, with the system recording interaction data in real-time and providing feedback. After the trial, user experience was collected through questionnaires and brief interviews.

### 3.3 Preliminary Effects and Typical Cases

Based on small-scale trials, users received positive feedback in oral confidence, cultural awareness, and emotional expression. In a typical case, a user said "Thank you for your help." with a flat expression, and the system detected a potential difference between the neutral expression and cultural background. The digital human first smiled and explained the non-verbal habits of expressing gratitude in the target culture. User feedback:

> "The system told me that in Western culture, 'Thank you' needs to be accompanied by a smile to appear sincere. I wasn't aware of this before, and this cultural cue helped me pay more attention in actual communication."

This case vividly demonstrates the paradigm shift from "command response" to "emotional empathy."

---

## 4 Discussion and Contributions

### 4.1 Theoretical Contributions

1. **Emotion-Culture Interaction Model**: For the first time, Hofstede's cultural dimensions are introduced into a real-time emotion recognition system, proposing a computational framework where cultural distance affects emotional expression, used for dynamically adjusting emotion recognition thresholds and feedback strategies.

2. **Paradigm Shift from "Command Response" to "Emotional Empathy"**: For the first time, emotion-aware digital human interaction is achieved in real-time video calls, allowing digital humans to evolve from "tools" to "warm learning companions."

3. **Multimodal Emotion Fusion Education Paradigm**: Verified the synergistic effect of visual, audio, and text modalities in language learning scenarios in a laboratory environment.

### 4.2 Technical Contributions

1. **Real-time Multimodal Synchronization Architecture**: Implemented a real-time multimodal synchronization architecture that supports smooth real-time interaction in laboratory environments, providing technical reference for real-time emotional feedback in educational scenarios.

2. **Open-source Reference Implementation**: The system architecture and core module code will be open-sourced on the Gitee platform after paper acceptance for academic reuse.

3. **Emotion Decision Engine Mechanism**: Through dynamic adjustment of user emotion recognition and cross-cultural feedback strategies in frontend video calls, providing new ideas for the application of affective computing in education.

### 4.3 Practical Contributions

1. **Prototype System Verification**: Verified the technical feasibility and preliminary application effects of the system in a laboratory environment.

2. **International Student Oral Training Solution**: Provided an innovative solution for cross-cultural empathetic oral training.

3. **Interdisciplinary Collaboration Model**: Demonstrated the collaborative solution of real problems by computer science, education, linguistics, and psychology.

---

## 5 Demo Content

This demo will showcase the complete functionality of the LiwaPal system in a laboratory environment:

1. **Real-time Interaction Demo** (5 minutes):
   - Scenario 1: Tension detection and encouraging feedback
   - Scenario 2: Cultural misunderstanding identification and correction
   - Scenario 3: Low engagement triggering gamification

2. **Technical Architecture Explanation** (3 minutes):
   - Real-time visualization of multimodal data flow
   - Decision engine state machine display

3. **Data Dashboard** (2 minutes):
   - Real-time emotion recognition results
   - User historical progress trajectory

**Live audience will see**: The complete process of a user saying "Thank you" with a flat expression → system recognition → digital human smile demonstration → cultural cue → user adjusting expression.

---

## 6 Conclusion

As a laboratory prototype, the LiwaPal system successfully crosses the disciplinary boundaries between computer science and education, providing innovative ideas for solving cross-cultural empathetic oral training for international students.

The core value of this demo lies in:

1. **Paradigm Shift**: Unlike existing systems that only process speech, LiwaPal is the first to integrate visual emotion analysis in real-time video calls, enabling digital humans to "feel" users' facial expressions and emotions, achieving a paradigm shift from "command response" to "emotional empathy."

2. **System Completeness**: Provides a complete technical architecture from data collection to intelligent feedback.

3. **Scalability**: Lays a solid foundation for future large-scale applications.

This study is currently in the laboratory prototype verification stage, and larger-scale experiments will be conducted in the future to verify educational effects.

**Acknowledgments**: This research received support from the Embodied Intelligence and Emotion Laboratory of East China Normal University led by Professor Yan Wang. We thank Zizhuo Wu, Jing Chen, Shiyu Wang, and Jiaqi Song for their contributions in system development.

---

## References

[1] Ministry of Education. (2023). China Study Abroad Development Report.

[2] D'Mello, S., & Graesser, A. (2012). Dynamics of affective states during complex learning. *Learning and Instruction*, 22(2), 145-157.

[3] Chen, L., et al. (2023). Real-time emotion-aware intelligent tutoring system. *Proceedings of EDM 2023*, 234-241.

[4] Wang, Y., et al. (2024). Multimodal classroom analytics: A framework for real-time teacher support. *Proceedings of LAK 2024*, 112-121.

[5] Pekrun, R. (2006). The control-value theory of achievement emotions. *Educational Psychology Review*, 18(4), 315-341.

[6] Hofstede, G. (2011). Dimensionalizing cultures: The Hofstede model in context. *Online Readings in Psychology and Culture*, 2(1), 8.

[7] Dosovitskiy, A., et al. (2021). An image is worth 16x16 words: Transformers for image recognition at scale. *ICLR 2021*.

[8] Eyben, F., et al. (2010). Opensmile: The munich versatile and fast open-source audio feature extractor. *ACM Multimedia*, 1459-1462.

[9] Devlin, J., et al. (2019). BERT: Pre-training of deep bidirectional transformers for language understanding. *NAACL*, 4171-4186.

[10] Baker, R. S., & Inventado, P. S. (2014). Educational data mining and learning analytics. *Learning Analytics*, 61-75.

[11] Kumar, A., et al. (2024). Cultural factors in learning analytics: A preliminary study. *Proceedings of EDM 2024*, 178-185.

---

## Appendix

**Code Availability**: The core system code will be open-sourced on the Gitee platform after paper acceptance.
