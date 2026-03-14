"""Audio mixer to combine take files into a single MP3 export."""

import os
from pydub import AudioSegment

class Mixer:
    """Combines multiple WAV files into a single MP3 file."""

    @staticmethod
    def mix_and_export(takes_paths, output_filepath):
        """
        Concatenate the sequence of WAV files in takes_paths and export to output_filepath.
        
        Args:
            takes_paths (list of str): Paths to the WAV files in order.
            output_filepath (str): Destination path for the MP3 file.
            
        Returns:
            bool: True if successful, False otherwise.
        """
        if not takes_paths:
            return False

        try:
            # Load the first take
            combined = AudioSegment.from_wav(takes_paths[0])
            
            # Concatenate the rest
            for path in takes_paths[1:]:
                if os.path.exists(path):
                    audio = AudioSegment.from_wav(path)
                    combined += audio
                    
            # Export as MP3
            # Requires ffmpeg to be installed on the system
            combined.export(
                output_filepath, 
                format="mp3", 
                bitrate="192k",
                parameters=["-q:a", "2"]  # VBR high quality
            )
            return True
            
        except Exception as e:
            raise RuntimeError(f"Error during mixing: {e}")
