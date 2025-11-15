from psychopy import visual, event, core, sound
import random
import pandas as pd
import sys

# Output file name
Out_Name='datafile' 

# Configure monitor (window size, color, units, screen mode)
win = visual.Window(size=(800,600), color='black', units='pix', fullscr='true')

# Load both sound files, one for left, one for right (stereo) 
sound_left = sound.Sound('/Users/ambre/Desktop/BREATH_session1/audioleft.wav')
sound_right = sound.Sound('/Users/ambre/Desktop/BREATH_session1/audioright.wav')

# Conditions:
# 1 = synchronous (image + sound on same side)
# 2 = asynchronous (image only)
# 3 = asynchronous (sound only)
# 4 = asynchronous (image + sound on different sides)
stimSeq = [1, 1, 1, 1, 1, 1, 2, 2, 3, 3, 4, 4]  # How much time each condition occur, here 50% synchronous 50% asynchronous
                  
# Randomise the conditions 
random.shuffle(stimSeq)           

# Prepare message and fixation cross
message = visual.TextStim(win, 'GET READY\n\nPress A for synchronous (stimuli on same side)\nPress S for asynchronous (stimuli not on same side)', 
                         color=(0.5, 0.5, 0.5), pos=(0, 0.0))
fix = visual.TextStim(win, '+', color=(0, 0, 0), pos=(0, 0.0))

# Main output variable (pandas data frame)
data = pd.DataFrame(columns=["condition", "condition_type", "image_side", "sound_side", "onset", "response", "RTs", "correct"])

# Show message to screen to explain rules before starting
message.draw()
win.flip()
core.wait(3) 

#Loop for the trials
for trial in range(0, len(stimSeq)):
    
    # Show fixation cross on black screen between trials
    fix.draw()
    win.flip()
    core.wait(0.5)  # 1 second inter-trial interval

    
    # Randomly choose sides for this trial
    image_side = random.choice(['left', 'right'])
    sound_side = random.choice(['left', 'right'])

   
    # Determine what to show based on condition
    show_image = False
    play_sound = False
    condition_type = ""
    
    if stimSeq[trial] == 1:  # Synchronous: image + sound on the same side
        show_image = True
        play_sound = True
        sound_side = image_side  # Make them be on the same side
        condition_type = "synchronous"
        correct_response = 's'
        
    elif stimSeq[trial] == 2:  # Asynchronous: image only
        show_image = True
        play_sound = False
        condition_type = "asynchronous_image"
        correct_response = 'a'
        
    elif stimSeq[trial] == 3:  # Asynchronous: sound only
        show_image = False
        play_sound = True
        condition_type = "asynchronous_sound"
        correct_response = 'a'
        
    elif stimSeq[trial] == 4:  # Asynchronous: image + sound on different sides
        show_image = True
        play_sound = True
        # Make sure they are on different sides
        if image_side == 'left':
            sound_side = 'right'
        else:
            sound_side = 'left'
        condition_type = "asynchronous_different_sides"
        correct_response = 'a'
    
    # Set image position based on side
    if show_image:
        if image_side == 'left':
            pict = visual.ImageStim(win, image='circle.png', pos=(-400, 0))
        else:
            pict = visual.ImageStim(win, image='circle.png', pos=(400, 0))
        pict.draw()
    
    # Clear response buffer
    event.clearEvents()
    
    # Show fixation and stimulus to screen
    fix.draw()
    win.flip()
    
    # Get onset time 
    onsetTime = core.getTime()
    
    # Play the appropriate sound based on side
    if play_sound:
        if sound_side == 'left':
            sound_left.play()
        else:
            sound_right.play()
    
    # Show stimulus for 2 sec
    core.wait(3)
    
    # Stop sounds
    sound_left.stop()
    sound_right.stop()
    
    # Get responses
    keys = event.getKeys(keyList=['a', 's'], timeStamped=True)
    
    print(keys)
    
    # Check if empty and get reaction times
    if keys == []:   
        rt = float('nan')
        resp = 'none'
        correct = 0
    else:
        resp = keys[0][0] 
        rt = keys[0][1] - onsetTime
        correct = 1 if resp == correct_response else 0
        
    # Store results in the data file (excel sheeet)
    data.loc[trial, "condition"] = stimSeq[trial]
    data.loc[trial, "condition_type"] = condition_type
    data.loc[trial, "image_side"] = image_side if show_image else 'none'
    data.loc[trial, "sound_side"] = sound_side if play_sound else 'none'
    data.loc[trial, "onset"] = onsetTime
    data.loc[trial, "response"] = resp
    data.loc[trial, "RTs"] = rt
    data.loc[trial, "correct"] = correct
    
    print(f"Trial {trial+1}: {condition_type} - Image: {image_side if show_image else 'none'} - Sound: {sound_side if play_sound else 'none'} - Response: {resp} - Correct: {correct}")

# Save to xls
data.to_excel(Out_Name + ".xlsx", index=False)
print(f"\nResults saved to: {Out_Name}.xlsx")
print(f"Accuracy: {data['correct'].mean() * 100:.1f}%")

# Clear and close
win.close()
core.quit()