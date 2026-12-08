# Audio SDK notes
Extracts from MacOSX.sdk. Line numbers refer to the framework headers.

## ScreenCaptureKit.framework/Headers/SCStream.h

28  @constant SCStreamOutputTypeAudio audio sample output type.
29  @constant SCStreamOutputTypeMicrophone microphone audio sample output type.
31  SCStreamOutputTypeAudio is an audio capture sample buffer. This sample buffer that is wrapping an audio buffer list. The format of the audio buffer is based on sampleRate and channelCount set in SCStreamConfiguration.
32  SCStreamOutputTypeMicrophone is a microphone audio capture sample buffer. This sample buffer that is wrapping an audio buffer list. The format of the audio buffer is based on the selected microphone capture device's native format.
36  SCStreamOutputTypeAudio API_AVAILABLE(macos(13.0), macCatalyst(18.2), ios(27.0), visionos(27.0), tvos(27.0)),
37  SCStreamOutputTypeMicrophone API_AVAILABLE(macos(15.0), macCatalyst(18.2), ios(27.0), visionos(27.0)) API_UNAVAILABLE(tvos)
315  @property(nonatomic, assign) BOOL capturesAudio API_AVAILABLE(macos(13.0), macCatalyst(18.2), ios(27.0), visionos(27.0), tvos(27.0));
380  @property(nonatomic, assign) BOOL captureMicrophone API_AVAILABLE(macos(15.0), macCatalyst(18.2)) API_UNAVAILABLE(ios, visionos, tvos);

## CoreAudio.framework/Headers/CATapDescription.h

42  This class describes a tap object that contains an input stream.  The input stream is a mix of all of the specified processes output audio.
60  Mix all processes to a stereo stream except the given processes.  Mono sources will be
61  duplicated in both right and left channels.
62  @param	processesObjectIDsToExcludeFromTap
63  An NSArray of NSNumbers where each NSNumber holds an AudioObjectID of the process object to exclude from the tap.
64  All other processes that output audio will be included in the tap.

## CoreAudio.framework/Headers/AudioHardwareTapping.h

34  @function       AudioHardwareCreateProcessTap
35  @abstract       This routine creates a new Tap using the provided description.
42  extern OSStatus
43  AudioHardwareCreateProcessTap(CATapDescription* inDescription,
44  AudioObjectID*  outTapID)                                     API_AVAILABLE(macos(14.2)) API_UNAVAILABLE(ios, watchos, tvos);
